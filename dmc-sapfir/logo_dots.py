"""Halftone the MAIS logo into dots for the animation: python3 logo_dots.py mais-logo.png > logo-dots.js
Each dot: [x, y, radius, class]  (0 red, 1 white, 2 lime, 3 yellow, 4 green), in a 760px-wide box centred at 0,0."""
import sys, json, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(int)
ys, xs = np.where(a[..., 3] > 20)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
a = a[y0:y1, x0:x1]
OUT_W, SP = 760, 12.5
scale = OUT_W / a.shape[1]; cell = SP / scale
def cls(r, g, b):
    if min(r, g, b) > 200: return 1
    if r > 150 and g < 120: return 0
    if r > 180 and 90 <= g <= 215 and b < 90 and r - g >= 30: return 3
    if g > 150 and r > 110 and b < 130: return 2
    if g > 70 and r < 120: return 4
    return -1
dots, yellow = [], []
H, W = a.shape[:2]
for cy in np.arange(cell / 2, H, cell):
    for cx in np.arange(cell / 2, W, cell):
        blk = a[int(cy - cell / 2):int(cy + cell / 2), int(cx - cell / 2):int(cx + cell / 2)]
        al = blk[..., 3] / 255.0; cov = al.mean()
        if cov < .12: continue
        op = blk[blk[..., 3] > 200][:, :3]
        if not len(op): continue
        votes = np.bincount([c for c in (cls(*p) for p in op) if c >= 0], minlength=5)
        if votes.sum() == 0: continue
        k = int(votes.argmax())
        x, y = (cx - W / 2) * scale, (cy - H / 2) * scale
        dots.append([round(x, 1), round(y, 1), round(SP * .5 * min(1, cov) ** .5, 2), k])
        if k == 3: yellow.append((x, y))
# top yellow ball centre
yl = np.array(yellow); top = yl[yl[:, 1] < yl[:, 1].min() + 40].mean(0)
print('const LOGO = ' + json.dumps({'w': OUT_W, 'h': round(H * scale), 'sp': SP, 'top': [round(top[0], 1), round(top[1], 1)], 'dots': dots}, separators=(',', ':')) + ';')
