// Renders index.html frame by frame and encodes an MP4.
// Usage: node motion/pollen-dot/render.js [outDir] [--sheet]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const FPS = 30;
const here = __dirname;
const out = path.resolve(process.argv[2] || path.join(here, 'out'));
const sheetOnly = process.argv.includes('--sheet');

(async () => {
  const frames = path.join(out, 'frames');
  fs.rmSync(frames, { recursive: true, force: true });
  fs.mkdirSync(frames, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript(() => { window.__RENDER_MODE__ = true; });
  await page.goto('file://' + path.join(here, 'index.html'));
  const dur = await page.evaluate(() => window.DURATION);
  const times = sheetOnly
    ? Array.from({ length: 32 }, (_, i) => i * dur / 32)
    : Array.from({ length: Math.round(dur * FPS) }, (_, i) => i / FPS);
  for (let i = 0; i < times.length; i++) {
    const data = await page.evaluate(t => { window.render(t); return document.getElementById('c').toDataURL('image/png'); }, times[i]);
    fs.writeFileSync(path.join(frames, String(i).padStart(4, '0') + '.png'), Buffer.from(data.split(',')[1], 'base64'));
  }
  await browser.close();
  if (sheetOnly) {
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(frames, '%04d.png'),
      '-vf', 'scale=216:-1,tile=8x4', '-frames:v', '1', path.join(out, 'sheet.jpg')]);
  } else {
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(frames, '%04d.png'),
      '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
      path.join(out, 'pollen-dot.mp4')]);
  }
  console.log('done', out);
})();
