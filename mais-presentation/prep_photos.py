"""Client photos (from the Mais_2026 PDF, src/photos/) -> photos.js for the dot-reveal photo inserts.

  python3 prep_photos.py

For each insert: crop to the frame's aspect around a focus point, resize to 1.25x the on-screen size
(room for a slow zoom), embed as a JPEG data URL (file:// images would taint the canvas), and sample a dot grid
in the photo's own colours. In the video the dots fly in, the sharp photo resolves out of them and,
on exit, breaks back into dots.
  PH[name] = {w, h, shape: 'circle'|'round', src, dots: [[x, y, r, '#rrggbb'], ...]}   (x, y from the frame's top-left)
"""
import os, io, json, base64, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SP, SUP = 16, 1.25
#        name        source  w    h    shape     focus (fraction of the source)
SPECS = [('field',    '034', 900, 260, 'round',  (.5, .62)),
         ('breeder1', '014', 230, 230, 'circle', (.5, .5)),
         ('breeder2', '021', 230, 230, 'circle', (.5, .5)),
         ('chile',    '017', 440, 440, 'circle', (.5, .5)),
         ('seeder',   '032', 560, 560, 'circle', (.5, .5)),
         ('plant',    '037', 900, 400, 'round',  (.5, .5)),
         ('grain',    '044', 280, 280, 'circle', (.5, .5)),
         ('silage',   '045', 280, 280, 'circle', (.5, .5)),
         ('sweet',    '046', 280, 280, 'circle', (.5, .5)),
         ('border',   '049', 300, 300, 'circle', (.3, .62)),
         ('team',     '013', 900, 330, 'round',  (.5, .52))]

def crop(im, w, h, fx, fy):
    W, H = im.size; ar = w / h
    cw, ch = (W, W / ar) if W / H < ar else (H * ar, H)
    if ar == 1 and W == H: cw = ch = W * .97          # circle sources: stay inside the printed circle
    x0 = min(max(0, fx * W - cw / 2), W - cw); y0 = min(max(0, fy * H - ch / 2), H - ch)
    return im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))

PH = {}
for name, src, w, h, shape, (fx, fy) in SPECS:
    im = crop(Image.open(os.path.join(HERE, 'src', 'photos', f'i-{src}.png')).convert('RGB'), w, h, fx, fy)
    big = im.resize((round(w * SUP), round(h * SUP)), Image.LANCZOS)
    buf = io.BytesIO(); big.save(buf, 'JPEG', quality=86, optimize=True)
    a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float)
    dots = []
    for cy in np.arange(SP / 2, h, SP):
        for cx in np.arange(SP / 2, w, SP):
            if shape == 'circle' and (cx - w / 2) ** 2 + (cy - h / 2) ** 2 > (w / 2 - SP * .4) ** 2: continue
            blk = a[int(cy - SP / 2):int(cy + SP / 2), int(cx - SP / 2):int(cx + SP / 2)].reshape(-1, 3).mean(0)
            dots.append([round(cx, 1), round(cy, 1), round(SP * .46, 2), '#%02x%02x%02x' % tuple(int(v) for v in blk)])
    PH[name] = {'w': w, 'h': h, 'shape': shape, 'src': 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode(), 'dots': dots}
    print(f'{name:9s} {w}x{h} {shape:6s} {len(dots):5d} dots {len(buf.getvalue()) // 1024} KB')

with open(os.path.join(HERE, 'photos.js'), 'w') as f:
    f.write('const PH = ' + json.dumps(PH, separators=(',', ':')) + ';\n')
