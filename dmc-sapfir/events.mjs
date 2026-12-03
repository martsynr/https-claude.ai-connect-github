// Dump animation event timings (dot keyframes, scene windows, counters) to events.json for sound design.
import { createRequire } from 'module';
import { writeFileSync } from 'fs';
import path from 'path';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(new URL(import.meta.url).pathname);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://' + here + '/index.html?render'); await p.evaluate(() => window.ready);
const ev = await p.evaluate(() => ({ DUR, VO, kf: KF, scenes: scenes.map(s => ({ a: s.a, b: s.b, exit: s.exitAt ?? s.b - .5 })), lv: S.s3.lv, ring: S.s4.t }));
writeFileSync(here + '/events.json', JSON.stringify(ev, null, 1)); await b.close();
