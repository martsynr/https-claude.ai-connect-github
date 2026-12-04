// usage: node render.mjs out.mp4            -> full video
//        node render.mjs --stills dir t1 t2 -> PNG stills at times
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { spawn, execFileSync } from 'child_process';
import { writeFileSync, mkdirSync, existsSync } from 'fs';
import path from 'path';
const here = path.dirname(new URL(import.meta.url).pathname);
const args = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', e => console.error('PAGE', e));
await page.goto('file://' + here + '/index.html?render');
await page.evaluate(() => window.ready);
const grab = t => page.evaluate(t => { render(t); return document.getElementById('cv').toDataURL('image/png'); }, t);
if (args[0] === '--stills') {
  mkdirSync(args[1], { recursive: true });
  for (const t of args.slice(2)) writeFileSync(`${args[1]}/t${(+t).toFixed(2).padStart(5,'0')}.png`, Buffer.from((await grab(+t)).split(',')[1], 'base64'));
} else {
  const fps = 30, [dur, vo] = await page.evaluate(() => [DUR, 0]), out = args[0] || 'out/mais-presentation.mp4';
  mkdirSync(path.dirname(out), { recursive: true });
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', ...(existsSync(here + '/voiceover.mp3') ? ['-i', here + '/voiceover.mp3', '-filter_complex', `[1:a]adelay=${Math.round(vo*1000)}:all=1,apad[a]`, '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < fps * dur; f++) {
    const buf = Buffer.from((await grab(f / fps)).split(',')[1], 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log('frame', f);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  // add synthesized SFX under the voice (sound.py -> out/sfx.wav, mixed by mix.sh)
  if (existsSync(here + '/out/sfx.wav')) execFileSync(here + '/mix.sh', [path.resolve(out)], { stdio: 'inherit' });
}
await browser.close();
