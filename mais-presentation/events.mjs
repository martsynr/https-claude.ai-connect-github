// Dump animation timings (dot keyframes, sound cues, scene windows) -> events.json for sound.py
import { createRequire } from 'module';
import { writeFileSync } from 'fs';
import path from 'path';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(new URL(import.meta.url).pathname);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://' + here + '/index.html?render'); await p.evaluate(() => window.ready);
const ev = await p.evaluate(() => ({ DUR, kf: KF, sfx: SFX, scenes: scenes.map(s => ({ a: s.a, b: s.b, noExit: !!s.noExit })) }));
writeFileSync(here + '/events.json', JSON.stringify(ev, null, 1)); await b.close();
