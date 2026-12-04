"""Halftone source images from the company PDF into dot data: python3 prep.py > data.js
src/founder.png  -> FOUNDER dots [x, y, r]        (white background removed by flood fill)
src/export-map.png -> MAP dots [x, y, r, k]        (k: 0 land, 1 export country)"""
import json, numpy as np
from PIL import Image, ImageDraw

def founder(path, out_h=900, sp=13):
    im = Image.open(path).convert('RGB')
    mask = im.copy()
    for c in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), (im.width // 2, 0)]:
        ImageDraw.floodfill(mask, c, (255, 0, 255), thresh=28)
    m = np.array(mask); bg = (m[..., 0] == 255) & (m[..., 1] == 0) & (m[..., 2] == 255)
    lum = np.array(im.convert('L')).astype(float) / 255
    s = out_h / im.height; cell = sp / s; dots = []
    for cy in np.arange(cell / 2, im.height, cell):
        for cx in np.arange(cell / 2, im.width, cell):
            y0, y1, x0, x1 = int(cy - cell / 2), int(cy + cell / 2), int(cx - cell / 2), int(cx + cell / 2)
            fg = ~bg[y0:y1, x0:x1]
            if fg.mean() < .3: continue
            v = lum[y0:y1, x0:x1][fg].mean()
            v = min(1, max(0, (v - .08) / .85)) ** .9
            r = sp * .5 * (.18 + .82 * v)
            dots.append([round((cx - im.width / 2) * s, 1), round(cy * s, 1), round(r, 2)])
    return {'w': round(im.width * s), 'h': out_h, 'sp': sp, 'dots': dots}

def export_map(path, out_w=1080, sp=9):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    H, W = a.shape[:2]; s = out_w / W; cell = sp / s; dots = []
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    yellow = (r > 200) & (g > 150) & (b < 120)
    land = (r > 200) & (g > 200) & (b > 200)
    for cy in np.arange(cell / 2, H, cell):
        for cx in np.arange(cell / 2, W, cell):
            sl = (slice(int(cy - cell / 2), int(cy + cell / 2)), slice(int(cx - cell / 2), int(cx + cell / 2)))
            yv, lv = yellow[sl].mean(), land[sl].mean()
            if yv > .35: dots.append([round(cx * s, 1), round(cy * s, 1), round(sp * .42, 2), 1])
            elif lv > .45: dots.append([round(cx * s, 1), round(cy * s, 1), round(sp * .22, 2), 0])
    return {'w': out_w, 'h': round(H * s), 'sp': sp, 'kyiv': [round(693 * s, 1), round(338 * s, 1)], 'dots': dots}

print('const FOUNDER = ' + json.dumps(founder('src/founder.png'), separators=(',', ':')) + ';')
print('const MAPD = ' + json.dumps(export_map('src/export-map.png'), separators=(',', ':')) + ';')
