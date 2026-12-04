"""Brand graphics -> dot data for the animation:  python3 prep_brand.py  -> brand.js

Inputs (src/brand/, from the client):
  ukraine.svg       dot map of Ukraine (513 circles) -> UA: dots tagged by natural zone + oblast
  corn-cob.svg      line icon  -> COB: halftone dots (0 outline, 1 kernel cell)
  corn-section.svg  line icon  -> SEC: halftone dots (0 outline, 1 kernel, 2 core)
  logo-vector.png   crisp logo rendered from mais-logo.svg (same crop as logo-dots.js) -> LOGOIMG data URL
The two corn icons are rasterised first with Chromium (svg2png in render.mjs's environment):
  node raster.mjs   (writes src/brand/corn-cob.png, src/brand/corn-section.png)
"""
import re, json, base64, os, numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
B = lambda f: os.path.join(HERE, 'src', 'brand', f)

# ---- Ukraine map ----
s = open(B('ukraine.svg')).read()
pts = [(float(a) - 7.99, float(b)) for a, b in re.findall(r'd="M([\d.]+),([\d.]+)c', s)]
# approximate geo fit of the icon: lon 22.14..40.22 -> x 8..1072, lat 52.38..44.39 -> y 8..698
gx = lambda lon: 8 + (lon - 22.14) / 18.08 * 1064
gy = lambda lat: 8 + (52.38 - lat) / 7.99 * 690
lon = lambda x: 22.14 + (x - 8) / 1064 * 18.08
lat = lambda y: 52.38 - (y - 8) / 690 * 7.99
def steppe_lat(lo):            # rough southern boundary of the forest-steppe
    return float(np.interp(lo, [22, 28.5, 31, 35, 39.5, 41], [48.0, 47.9, 48.0, 48.8, 49.8, 50.0]))
def polissia_lat(lo):          # rough southern boundary of the mixed-forest zone (Polissia)
    return float(np.interp(lo, [22, 26, 30, 33, 35, 41], [50.9, 50.7, 50.6, 51.0, 51.6, 52.5]))
OBL = {  # oblast centres (lon, lat) and ellipse radii in map units
    'dnipro': (35.0, 48.3, 105, 72), 'ternopil': (25.55, 49.4, 40, 62),
    'khmel': (27.0, 49.5, 48, 68), 'chern': (26.0, 48.3, 60, 26), 'kyiv': (30.52, 50.45, 0, 0)}
dots = []
for x, y in pts:
    lo, la = lon(x), lat(y)
    zone = 0 if la < steppe_lat(lo) else 2 if la > polissia_lat(lo) else 1   # 0 steppe, 1 forest-steppe, 2 forest
    ob, best = '', 9
    for k, (olo, ola, rx, ry) in OBL.items():
        if not rx: continue
        d = ((x - gx(olo)) / rx) ** 2 + ((y - gy(ola)) / ry) ** 2
        if d < 1 and d < best: ob, best = k, d
    dots.append([round(x, 1), round(y, 1), zone, ob])
UA = {'w': 1080, 'h': 706, 'r': 7.99, 'dots': dots,
      'pin': {k: [round(gx(v[0]), 1), round(gy(v[1]), 1)] for k, v in OBL.items()}}

# ---- corn icons: halftone outline + filled cells ----
def halftone(png, out_w, sp, core_r=None):
    a = np.pad(np.array(Image.open(png).convert('L')), 6, constant_values=255) < 128   # True = ink (padded: icons touch the edge)
    im = Image.fromarray(np.where(a, 0, 255).astype('uint8')).copy()   # copy: fromarray images are read-only for floodfill
    ImageDraw.floodfill(im, (0, 0), 128)                       # mark the outside
    m = np.array(im); outside = m == 128; inside = m == 255
    H, W = a.shape; sc = out_w / W; cell = sp / sc
    res = []
    for cy in np.arange(cell / 2, H, cell):
        for cx in np.arange(cell / 2, W, cell):
            sl = np.s_[int(cy - cell / 2):int(cy + cell / 2), int(cx - cell / 2):int(cx + cell / 2)]
            ink, ins = a[sl].mean(), inside[sl].mean()
            x, y = (cx - W / 2) * sc, (cy - H / 2) * sc
            if ink > .18: res.append([round(x, 1), round(y, 1), round(sp * .5 * min(1, ink * 1.6) ** .5, 2), 0])
            elif ins > .9:
                k = 2 if core_r and (x * x + y * y) ** .5 < core_r else 1
                res.append([round(x, 1), round(y, 1), round(sp * .36, 2), k])
    return {'w': out_w, 'h': round(H * sc), 'dots': res}
COB = halftone(B('corn-cob.png'), 520, 15)
SEC = halftone(B('corn-section.png'), 300, 11, core_r=60)

logo = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(HERE, 'logo-vector.png'), 'rb').read()).decode()
with open(os.path.join(HERE, 'brand.js'), 'w') as f:
    j = lambda o: json.dumps(o, separators=(',', ':'), ensure_ascii=False)
    f.write(f'const UA = {j(UA)};\nconst COB = {j(COB)};\nconst SEC = {j(SEC)};\nconst LOGOIMG = "{logo}";\n')
print('brand.js:', len(dots), 'map dots,', len(COB['dots']), 'cob dots,', len(SEC['dots']), 'section dots,',
      {k: sum(d[3] == k for d in dots) for k in OBL}, 'zones', np.bincount([d[2] for d in dots]))
