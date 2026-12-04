// Rasterise the client's SVGs with Chromium (no Inkscape/cairo here): node raster.mjs
//   src/brand/corn-cob.svg, corn-section.svg -> .png (black on white, for prep_brand.py)
//   src/brand/mais-logo.svg -> logo-vector.png (transparent, cropped to the logo, 1520 px wide; same crop logo_dots.py uses)
import { createRequire } from 'module';
import { readFileSync } from 'fs';
import path from 'path';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(new URL(import.meta.url).pathname), br = here + '/src/brand/';
const b = await chromium.launch();
async function shot(svgFile, out, w, h, bg) {
  const p = await b.newPage({ viewport: { width: w, height: h } });
  const svg = readFileSync(svgFile, 'utf8').replace('<svg ', `<svg width="${w}" height="${h}" `);
  await p.setContent(`<html><body style="margin:0;background:${bg || 'transparent'}">${svg}</body></html>`);
  await p.screenshot({ path: out, omitBackground: !bg }); await p.close();
}
await shot(br + 'corn-cob.svg', br + 'corn-cob.png', 905, 1043, '#fff');
await shot(br + 'corn-section.svg', br + 'corn-section.png', 1010, 1019, '#fff');
await shot(br + 'mais-logo.svg', br + 'mais-logo-big.png', 2834, 2837);
await b.close();
// crop + resize the logo in python/PIL (prep step shared with logo_dots.py)
const { execFileSync } = await import('child_process');
execFileSync('python3', ['-c', `
from PIL import Image; import numpy as np
im = Image.open('${br}mais-logo-big.png').convert('RGBA'); a = np.array(im)
ys, xs = np.where(a[..., 3] > 20); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
im.resize((1520, round(im.size[1] * 1520 / im.size[0])), Image.LANCZOS).save('${here}/logo-vector.png')`]);
console.log('rasterised; now: python3 ../dmc-sapfir/logo_dots.py logo-vector.png > logo-dots.js && python3 prep_brand.py');
