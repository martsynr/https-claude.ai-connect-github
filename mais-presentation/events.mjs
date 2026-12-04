// Dump animation timings (dot keyframes, sound cues, scene windows) -> events.json for sound.py
import { createRequire } from 'module';
import { writeFileSync } from 'fs';
import path from 'path';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(new URL(import.meta.url).pathname);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://' + here + '/index.html?render'); await p.evaluate(() => window.ready);
// page timings are in voice time; shift everything by VO into video time
const ev = await p.evaluate(() => ({ DUR, VO, kf: KF.map(k => ({ ...k, t: k.t + VO })), sfx: SFX.map(c => ({ ...c, t: c.t + VO })), scenes: scenes.map(s => ({ a: s.a + VO, b: s.b + VO, noExit: !!s.noExit })) }));
writeFileSync(here + '/events.json', JSON.stringify(ev, null, 1)); await b.close();
