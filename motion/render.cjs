// Renders a motion piece (a folder with index.html exposing window.render(t),
// window.DURATION and optionally window.READY) frame by frame and encodes an MP4.
// Usage: node motion/render.cjs <pieceDir> [outDir] [--sheet] [--fps=30]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const args = process.argv.slice(2);
const flags = args.filter(a => a.startsWith('--'));
const [pieceArg, outArg] = args.filter(a => !a.startsWith('--'));
if (!pieceArg) { console.error('usage: node motion/render.cjs <pieceDir> [outDir] [--sheet] [--fps=30]'); process.exit(1); }
const piece = path.resolve(pieceArg);
const name = path.basename(piece);
const out = path.resolve(outArg || path.join(piece, 'out'));
const sheetOnly = flags.includes('--sheet');
const FPS = Number((flags.find(f => f.startsWith('--fps=')) || '--fps=30').split('=')[1]);

(async () => {
  const frames = path.join(out, 'frames');
  fs.rmSync(frames, { recursive: true, force: true });
  fs.mkdirSync(frames, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage();
  await page.addInitScript(() => { window.__RENDER_MODE__ = true; });
  await page.goto('file://' + path.join(piece, 'index.html'));
  await page.evaluate(() => window.READY || true);
  const dur = await page.evaluate(() => window.DURATION);
  const times = sheetOnly
    ? Array.from({ length: 24 }, (_, i) => i * dur / 24)
    : Array.from({ length: Math.round(dur * FPS) }, (_, i) => i / FPS);
  for (let i = 0; i < times.length; i++) {
    const data = await page.evaluate(t => { window.render(t); return document.querySelector('canvas').toDataURL('image/png'); }, times[i]);
    fs.writeFileSync(path.join(frames, String(i).padStart(4, '0') + '.png'), Buffer.from(data.split(',')[1], 'base64'));
  }
  await browser.close();
  if (sheetOnly) {
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(frames, '%04d.png'),
      '-vf', 'crop=iw:ih*0.4:0:ih*0.3,scale=270:-1,tile=6x4', '-frames:v', '1', path.join(out, 'sheet.jpg')]);
  } else {
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(frames, '%04d.png'),
      '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
      path.join(out, name + '.mp4')]);
  }
  console.log('done', out);
})();
