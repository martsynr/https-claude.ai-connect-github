"""Client photos (from the Mais_2026 PDF, src/photos/) -> photos.js for the 16:9 version.
Photos are shown as plain photos (no dot stylisation): crop to the frame's aspect around a focus point,
resize to 1.25x the on-screen size (room for a slow push-in), embed as data URLs (file:// would taint the canvas).
'cut' = the founder portrait with its white background removed (PNG with alpha).
  python3 prep_photos.py
"""
import os, io, json, base64, numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SUP = 1.25
#        name        source  w    h    shape     focus
SPECS = [('field',    '034', 720, 760, 'round',  (.5, .6)),
         ('founder',  '007', 547, 820, 'cut',    (.5, .5)),
         ('breeder1', '014', 240, 240, 'circle', (.5, .5)),
         ('breeder2', '021', 240, 240, 'circle', (.5, .5)),
         ('chile',    '017', 600, 600, 'circle', (.5, .5)),
         ('seeder',   '032', 600, 600, 'circle', (.5, .5)),
         ('plant',    '037', 820, 600, 'round',  (.5, .5)),
         ('grain',    '044', 260, 260, 'circle', (.5, .5)),
         ('silage',   '045', 260, 260, 'circle', (.5, .5)),
         ('sweet',    '046', 260, 260, 'circle', (.5, .5)),
         ('border',   '049', 380, 380, 'circle', (.3, .62)),
         ('team',     '013', 760, 640, 'round',  (.5, .5))]

def crop(im, w, h, fx, fy):
    W, H = im.size; ar = w / h
    cw, ch = (W, W / ar) if W / H < ar else (H * ar, H)
    if ar == 1 and W == H: cw = ch = W * .97          # circle sources: stay inside the printed circle
    x0 = min(max(0, fx * W - cw / 2), W - cw); y0 = min(max(0, fy * H - ch / 2), H - ch)
    return im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))

def cutout(im):
    """white studio background -> transparent (flood fill from the edges)"""
    a = np.asarray(im.convert('RGB')).astype(int)
    m = Image.fromarray(((a.min(2) > 238) * 255).astype('uint8')).copy()
    for xy in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), (im.width // 2, 0)]:
        if m.getpixel(xy) == 255: ImageDraw.floodfill(m, xy, 128)
    alpha = np.where(np.asarray(m) == 128, 0, 255).astype('uint8')
    out = im.convert('RGBA'); out.putalpha(Image.fromarray(alpha))
    return out

PH = {}
for name, src, w, h, shape, (fx, fy) in SPECS:
    im = Image.open(os.path.join(HERE, 'src', 'photos', f'i-{src}.png'))
    if shape == 'cut':
        im = cutout(im); fmt, mime = 'PNG', 'image/png'
    else:
        im = crop(im.convert('RGB'), w, h, fx, fy); fmt, mime = 'JPEG', 'image/jpeg'
    big = im.resize((round(w * SUP), round(h * SUP)), Image.LANCZOS)
    buf = io.BytesIO(); big.save(buf, fmt, **({'quality': 86, 'optimize': True} if fmt == 'JPEG' else {'optimize': True}))
    PH[name] = {'w': w, 'h': h, 'shape': shape, 'src': f'data:{mime};base64,' + base64.b64encode(buf.getvalue()).decode()}
    print(f'{name:9s} {w}x{h} {shape:6s} {len(buf.getvalue()) // 1024} KB')

with open(os.path.join(HERE, 'photos.js'), 'w') as f:
    f.write('const PH = ' + json.dumps(PH, separators=(',', ':')) + ';\n')
