"""Різдвяна листівка Mais: зірка спалахує вдалині, камера наближається,
зірка перетворюється на сніжинку з кукурудзи.

Запуск:  python3 render.py card.webp   ->  frames/ + mais-christmas.mp4
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

SRC = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".webp") else os.path.join(os.path.dirname(os.path.abspath(__file__)), "card.webp")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mais-christmas.mp4")
W, H, FPS, DUR = 1080, 1920, 30, 11.0
N = int(FPS * DUR)
BG = np.array([11, 60, 41], np.float32)
CX, CY = 543.0, 597.0          # центр сніжинки на листівці

card = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)

# --- шари з листівки ------------------------------------------------------
diff = np.abs(card - BG).sum(2)
# сніжинка: білі лінії -> альфа
flake_a = np.clip((card.mean(2) - 60) / 150, 0, 1)
flake_a[1135:] = 0
FLAKE = Image.fromarray((flake_a * 255).astype(np.uint8))
# логотип, текст, смужка: альфа за відстанню від тла
def layer(y0, y1):
    a = np.clip((diff - 25) / 90, 0, 1)
    a[:y0] = 0; a[y1:] = 0
    return a[..., None]
LOGO_A, TEXT_A, STRIPE_A = layer(1160, 1440), layer(1470, 1670), layer(1830, 1880)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def ease(t):  # easeInOutCubic
    t = min(max(t, 0), 1)
    return 4*t*t*t if t < .5 else 1 - (-2*t + 2)**3 / 2
def eout(t):
    t = min(max(t, 0), 1); return 1 - (1 - t)**3
def seg(t, a, b): return min(max((t - a) / (b - a), 0), 1)

# --- різдвяна зірка (процедурно) -----------------------------------------
def star(size, rot, intensity):
    """Повертає карту яскравості зірки радіуса size навколо (CX, CY)."""
    dx, dy = xx - CX, yy - CY
    r = np.sqrt(dx*dx + dy*dy) + 1e-3
    ang = np.arctan2(dy, dx) - rot
    out = np.exp(-(r / (0.09*size))**2) * 1.6           # ядро
    out += np.exp(-r / (0.35*size)) * 0.35              # ореол
    for k, (n, ln, w) in enumerate([(4, 1.0, 0.012), (4, 0.55, 0.018)]):
        off = 0 if k == 0 else math.pi / 4
        a = (ang - off) % (2*math.pi / n)
        a = np.minimum(a, 2*math.pi / n - a)            # кутова відстань до променя
        across = a * r
        ray = np.exp(-(across / (w*size + 1.2))**2) * np.exp(-r / (ln*size*0.55))
        out += ray * (1.0 if k == 0 else 0.6)
    return out * intensity

# --- частинки (сніговий пил у 3D для руху камери) -------------------------
rng = np.random.default_rng(7)
P = 420
px, py = rng.uniform(-1.6, 1.6, P), rng.uniform(-2.6, 2.6, P)
pz = rng.uniform(0.3, 6.0, P)
ptw = rng.uniform(0, 2*math.pi, P)

def particles(t, cam_z, fade):
    img = Image.new("L", (W, H), 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    for i in range(P):
        z = (pz[i] - cam_z) % 6.0 + 0.15
        sx = CX + px[i] / z * 420
        sy = CY + (py[i] + 0.05*t) / z * 420
        if not (-20 < sx < W+20 and -20 < sy < H+20): continue
        rad = max(0.7, 2.6 / z)
        tw = 0.55 + 0.45*math.sin(ptw[i] + t*3.1)
        b = int(255 * min(1, 0.9 / z) * tw * fade)
        d.ellipse([sx-rad, sy-rad, sx+rad, sy+rad], fill=b)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255

# --- таймлайн --------------------------------------------------------------
# 0.0–1.2  темрява, пил       1.2–2.4 зірка спалахує вдалині
# 2.4–5.0  камера наближається, зірка росте
# 4.6–6.6  зірка розкривається в сніжинку
# 6.8–8.6  логотип, напис, смужка        8.6–11 тримаємо кадр
def frame_at(t, dust=True):
    frame = np.broadcast_to(BG, (H, W, 3)).copy()
    # легка віньєтка
    v = 1 - 0.35 * np.clip(((xx-CX)/W)**2 + ((yy-CY)/H)**2 * 1.4, 0, 1)
    frame *= v[..., None]

    # камера: позиція для частинок
    cam = 2.2 * ease(seg(t, 1.5, 6.5)) + 0.04 * t
    dust_fade = 0.25 + 0.75*seg(t, 0.2, 1.2) - 0.55*seg(t, 6.5, 8.5)
    if dust:
        pd = particles(t, cam, dust_fade)
        frame += pd[..., None] * np.array([230, 240, 228]) * 0.55

    # зірка
    flare = eout(seg(t, 1.2, 2.2))
    grow = ease(seg(t, 2.2, 5.2))
    size = 28 + 520 * grow                                # «наближення»
    pulse = 1 + 0.12*math.sin(t*7.0) * (1 - grow)
    star_int = flare * pulse * (1 - ease(seg(t, 5.0, 6.6)))
    if star_int > 0.002:
        s = star(size, 0.25*grow + 0.05*t, star_int)
        col = np.array([255, 238, 190]) * (1 - grow) + np.array([245, 252, 245]) * grow
        frame += np.clip(s, 0, 3)[..., None] * col * 0.9

    # сніжинка проростає з центру
    rev = ease(seg(t, 4.6, 7.0))
    if rev > 0:
        sc = 0.55 + 0.45 * eout(seg(t, 4.6, 7.6))
        rot = -0.5 * (1 - eout(seg(t, 4.6, 7.8)))
        # афінне перетворення навколо центру
        c, s_ = math.cos(rot), math.sin(rot)
        a, b = c/sc, s_/sc
        tf = FLAKE.transform((W, H), Image.AFFINE,
                             (a, b, CX - a*CX - b*CY, -b, a, CY + b*CX - a*CY),
                             resample=Image.BICUBIC)
        fa = np.asarray(tf, np.float32) / 255
        r = np.sqrt((xx-CX)**2 + (yy-CY)**2)
        R = 40 + 620 * rev
        mask = np.clip((R - r) / 60, 0, 1)
        edge = np.exp(-((r - R) / 45)**2) * (1 - rev) * 1.6  # світний фронт
        fa_m = fa * mask
        frame = frame * (1 - fa_m[..., None]) + fa_m[..., None] * np.array([246, 250, 246])
        frame += (fa * edge)[..., None] * np.array([255, 240, 200]) * 0.8
        # м'яке сяйво під сніжинкою після появи
        glow = np.exp(-(r / 380)**2) * 0.10 * eout(seg(t, 5.5, 7.5)) * (0.85 + 0.15*math.sin(t*1.6))
        frame += glow[..., None] * np.array([220, 240, 200])

    # спалах у момент перетворення
    flash = math.exp(-((t - 5.4) / 0.35)**2) * 0.5
    if flash > 0.01:
        r = np.sqrt((xx-CX)**2 + (yy-CY)**2)
        frame += (np.exp(-(r/500)**2) * flash)[..., None] * np.array([255, 245, 215])

    # логотип, текст, смужка
    for A, t0, dy in [(LOGO_A, 6.8, 30), (TEXT_A, 7.4, 26)]:
        k = eout(seg(t, t0, t0 + 0.9))
        if k > 0:
            sh = int(round(dy * (1 - k)))
            AA = np.roll(A, sh, axis=0); CC = np.roll(card, sh, axis=0)
            frame = frame * (1 - AA*k) + CC * AA * k
    k = ease(seg(t, 8.0, 8.9))
    if k > 0:
        wipe = (xx < W * k)[..., None]
        A = STRIPE_A * wipe
        frame = frame * (1 - A) + card * A

    return frame


def main(n=N, out=OUT):
  os.makedirs("frames", exist_ok=True)
  for f in range(n):
    frame = frame_at(f / FPS)
    Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).save(f"frames/{f:04d}.png")
    if f % 30 == 0: print("frame", f, flush=True)
  subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", "frames/%04d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow",
                "-movflags", "+faststart", out], check=True)
  print("done", out)


if __name__ == "__main__":
    main()
