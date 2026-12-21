"""Частина 2: камера залітає за сніжинку, летить над рядками кукурудзи,
наближається впритул до волоті, далі логотип, привітання й сніжинка,
що повільно обертається 3 секунди.

Запуск: python3 part2.py   (поруч має лежати card.webp)
Склеює частину 1 (до T0) і частину 2 у mais-christmas.mp4
"""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as p1
from render import W, H, FPS, CX, CY, BG, ease, eout, seg

T0 = 9.5                 # де закінчується частина 1
DUR = 16.6
N = int(DUR * FPS)
SS = 2                   # суперсемплінг для ліній
LINE = np.array([246, 250, 246], np.float32)
HERE = os.path.dirname(os.path.abspath(__file__))
xx, yy = p1.xx, p1.yy

# ---------------- стан листівки в момент T0 (без пилу) --------------------
card_frame = p1.frame_at(T0, dust=False)
vign = (1 - 0.35 * np.clip(((xx-CX)/W)**2 + ((yy-CY)/H)**2 * 1.4, 0, 1))[..., None]
bgv = BG * vign
card_alpha = np.clip(np.abs(card_frame - bgv).sum(2) / 120, 0, 1)
CARD_RGBA = Image.fromarray(np.dstack([np.clip(card_frame, 0, 255), card_alpha*255]).astype(np.uint8), "RGBA")

# ---------------- поле кукурудзи (3D, лінійна графіка) --------------------
rng = np.random.default_rng(11)
ROW = 0.75               # міжряддя, м
STEP = 0.55              # крок рослин у ряду
ZT = 30.0                # z цільової рослини
XT = 0.375               # її ряд
ROWS = [XT + ROW*k for k in range(-7, 7)]
plants = []
for rx in ROWS:
    z = -3.0 + rng.uniform(0, STEP)
    while z < ZT + 45:
        plants.append(dict(x=rx + rng.normal(0, .03), z=z, h=rng.uniform(2.05, 2.35),
                           ph=rng.uniform(0, 6.3), rot=rng.uniform(0, 6.3),
                           nl=rng.integers(6, 9), lean=rng.normal(0, .04)))
        z += STEP * rng.uniform(.85, 1.15)
# цільова рослина
plants = [p for p in plants if not (abs(p["x"]-XT) < .1 and ZT - 1.4 < p["z"] < ZT + STEP)]
TARGET = dict(x=XT, z=ZT, h=2.2, ph=0.0, rot=0.9, nl=10, lean=0.0)
plants.append(TARGET)

def plant_geom(p, t, detail):
    """Список ламаних [(Nx3 точки, товщина_м)] у світових координатах."""
    out = []
    sway = 0.035*math.sin(t*1.3 + p["ph"]) + p["lean"]
    bx, bz, h = p["x"], p["z"], p["h"]
    def stem(y):
        k = (y/h)**2
        return bx + sway*k, bz + 0.5*sway*k
    ys = np.linspace(0, h, 7)
    out.append((np.array([[*stem(y)[:1], y, stem(y)[1]] for y in ys]), .022))
    # листя: шевронна дуга, як на сніжинці
    r = np.random.default_rng(int(p["z"]*100 + p["x"]*1000) & 0xffff)
    for i in range(p["nl"]):
        y0 = 0.35 + i * (h - 0.6) / p["nl"]
        a = p["rot"] + i * math.pi + r.normal(0, .35)
        L = r.uniform(.38, .58) * (1 - 0.35*i/p["nl"])
        sx, sz = stem(y0)
        s = np.linspace(0, 1, 7 if detail > 0 else 4)
        d = L * s
        lift = 0.55*L*np.sin(s*math.pi*0.75) - 0.30*L*s**2
        for side in ([-1, 1] if detail > 1 else [0]):
            wdt = 0.035 * np.sin(s*math.pi) * side
            pts = np.stack([sx + d*math.cos(a) - wdt*math.sin(a),
                            y0 + lift,
                            sz + d*math.sin(a) + wdt*math.cos(a)], 1)
            out.append((pts, .010))
    # качан
    if detail > 0:
        sx, sz = stem(1.05)
        a = p["rot"] + 0.5
        top = np.array([sx + .12*math.cos(a), 1.33, sz + .12*math.sin(a)])
        base = np.array([sx, 1.05, sz])
        ax = top - base
        nrm = np.array([-math.sin(a), 0, math.cos(a)]) * .045
        s = np.linspace(0, 1, 9)[:, None]
        bulge = np.sin(s*math.pi)
        out.append((base + ax*s + nrm*bulge, .010))
        out.append((base + ax*s - nrm*bulge, .010))
    # волоть
    tb = np.array([*stem(h)[:1], h, stem(h)[1]])
    tb[2] = stem(h)[1]
    spike = np.stack([np.full(6, tb[0]) + sway*.15*np.linspace(0, 1, 6)**2,
                      h + np.linspace(0, .42, 6), np.full(6, tb[2])], 1)
    out.append((spike, .012))
    nb = 9 if detail > 1 else 5
    for b in range(nb):
        a = p["rot"] + b * 2*math.pi/nb * 1.618
        y = h + 0.03 + 0.12*b/nb
        ln = 0.24 - 0.09*b/nb
        s = np.linspace(0, 1, 8)[:, None]
        dirv = np.array([math.cos(a), 0, math.sin(a)])
        br = tb + np.array([0, y-h, 0]) + dirv*ln*s*0.85 + np.array([0, 1, 0])*(0.55*ln*s - 0.30*ln*s**2)
        out.append((br, .008))
    if detail > 2:   # колоски «ялинкою» на кожній гілці й осі — як на кінцях сніжинки
        lines = [l for l, _ in out[-(nb+1):]]
        for li, br in enumerate(lines):
            n = 22 if li == 0 else 14
            for k in range(2, n):
                u = k / n
                i = u * (len(br)-1); j = int(i); f = i - j
                pnt = br[j]*(1-f) + br[min(j+1, len(br)-1)]*f
                tng = br[min(j+1, len(br)-1)] - br[j]; tng /= np.linalg.norm(tng) + 1e-6
                side = np.cross(tng, [0, 1, 0]) if li else np.array([1, 0, 0])
                if np.linalg.norm(side) < 1e-3: side = np.array([0, 0, 1])
                side = side / np.linalg.norm(side)
                up = np.cross(side, tng)
                for sg in (-1, 1):
                    q = pnt + (tng*0.6 + side*sg*0.55 + up*0.25) * 0.022
                    out.append((np.stack([pnt, q]), .004))
                    # пиляки, що звисають
                    if detail > 3 and k % 2 == 0:
                        out.append((np.stack([q, q + np.array([0, -.014, 0]) + side*sg*.004]), .003))
    return out

# ---------------- камера ---------------------------------------------------
def lerp(a, b, k): return a + (b - a) * k
TAS = np.array([XT, 2.2 + 0.17, ZT])
def camera(t):
    """позиція і точка погляду; t — локальний час частини 2"""
    u = ease(seg(t, 0.0, 11.0))
    end = TAS + np.array([-0.02, 0.05, -0.40])
    z = lerp(-6.0, end[2], u) + 0.10*ease(seg(t, 10.4, 12.6))
    y = 9.0 - 5.2*ease(seg(t, 0.0, 7.5)) - (3.8 - end[1])*ease(seg(t, 7.5, 11.0))
    x = lerp(XT + 0.375, end[0], ease(seg(t, 4.0, 10.5)))
    y += 0.03*math.sin(t*0.9)*(1 - ease(seg(t, 9, 11)))
    pos = np.array([x, y, z])
    far = pos + np.array([0, -math.tan(math.radians(28))*20, 20])
    look = lerp(far, TAS, ease(seg(t, 7.0, 10.8)))
    return pos, look

F = 1100.0
def basis(pos, look):
    fw = look - pos; fw /= np.linalg.norm(fw)
    rt = np.cross([0, 1, 0], fw); rt /= np.linalg.norm(rt)
    up = np.cross(fw, rt)
    return fw, rt, up

def draw_field(t, strength):
    pos, look = camera(t)
    fw, rt, up = basis(pos, look)
    img = Image.new("L", (W*SS, H*SS), 0)
    timg = Image.new("L", (W*SS, H*SS), 0)
    d, dt = ImageDraw.Draw(img), ImageDraw.Draw(timg)
    def proj(pts):
        rel = pts - pos; zz = rel @ fw
        zc = np.maximum(zz, 0.08)
        return (W/2 + F*(rel @ rt)/zc)*SS, (H/2 - F*(rel @ up)/zc)*SS, zz
    # борозни вздовж рядів
    for rx in ROWS:
        for off in (-0.37, 0.0):
            zs = np.linspace(max(pos[2]+0.5, -5), pos[2] + 34, 40)
            pts = np.stack([np.full_like(zs, rx+off), np.zeros_like(zs), zs], 1)
            sx, sy, zz = proj(pts)
            for i in range(len(zs)-1):
                if zz[i] < 0.3: continue
                a = math.exp(-zz[i]/8) * (0.35 if off else 0.18) * strength
                if a > 0.02:
                    d.line([(sx[i], sy[i]), (sx[i+1], sy[i+1])], fill=int(255*a), width=SS)
    items = []
    for p in plants:
        rel = np.array([p["x"], 1.2, p["z"]]) - pos
        zc = rel @ fw
        if zc < -1.5 or zc > 30: continue
        if abs(rel @ rt) > zc * 0.75 + 3: continue
        items.append((zc, p))
    items.sort(key=lambda a: -a[0])
    focus = ease(seg(t, 8.3, 10.8))
    for zc, p in items:
        is_t = p is TARGET
        dist = np.linalg.norm(np.array([p["x"], 2.4, p["z"]]) - pos)
        detail = 4 if (is_t and dist < 4) else 3 if dist < 2.5 else 2 if dist < 8 else 1 if dist < 16 else 0
        fog = math.exp(-max(zc, 0) / 7.5) * (1.0 if is_t else 0.8)
        dd = dt if is_t else d
        for pts, wm in plant_geom(p, T0 + t, detail):
            sx, sy, zz = proj(pts)
            if zz.max() < 0.08: continue
            near = np.clip((zz - 0.25)/0.9, 0, 1) if not is_t else np.clip((zz - 0.05)/0.1, 0, 1)
            wpx = min(1.0 + 0.35*F*wm/max(zz.mean(), .08), 7.0) * SS
            a = fog * near.mean() * strength
            if a < 0.02: continue
            dd.line(list(zip(sx.tolist(), sy.tolist())), fill=int(255*min(a, 1)), width=max(1, int(round(wpx))), joint="curve")
    others = img.resize((W, H), Image.LANCZOS)
    if focus > 0.02:
        others = others.filter(ImageFilter.GaussianBlur(7*focus))
    others = np.asarray(others, np.float32)/255 * (1 - 0.6*focus)
    target = np.asarray(timg.resize((W, H), Image.LANCZOS), np.float32)/255
    return np.maximum(others, target), pos, fw

# пил, як у частині 1, але прив'язаний до руху камери
def dust(t, fade):
    return p1.particles(T0 + t, 2.2 + 0.04*(T0+t) + 0.55*t, fade)

FLAKE = p1.FLAKE
def final_card(t, k_flake, rot_deg, k_logo, k_text, k_stripe):
    frame = bgv.copy() * np.ones((1, 1, 3), np.float32)
    if k_flake > 0:
        sc = 0.86 + 0.14*k_flake
        rot = math.radians(rot_deg)
        c, s_ = math.cos(rot), math.sin(rot)
        a, b = c/sc, s_/sc
        tf = FLAKE.transform((W, H), Image.AFFINE,
                             (a, b, CX - a*CX - b*CY, -b, a, CY + b*CX - a*CY), resample=Image.BICUBIC)
        fa = np.asarray(tf, np.float32)[..., None] / 255 * k_flake
        frame = frame*(1-fa) + fa*LINE
        r = np.sqrt((xx-CX)**2 + (yy-CY)**2)
        frame += (np.exp(-(r/380)**2) * 0.10 * k_flake)[..., None] * np.array([220, 240, 200])
    for A, k, dy in [(p1.LOGO_A, k_logo, 30), (p1.TEXT_A, k_text, 26)]:
        if k > 0:
            sh = int(round(dy*(1-k)))
            AA = np.roll(A, sh, 0); CC = np.roll(p1.card, sh, 0)
            frame = frame*(1-AA*k) + CC*AA*k
    if k_stripe > 0:
        A = p1.STRIPE_A * (xx < W*k_stripe)[..., None]
        frame = frame*(1-A) + p1.card*A
    return frame

# ---------------- таймлайн частини 2 --------------------------------------
# 0.0–2.8  наліт на сніжинку, вона розлітається повз камеру, за нею поле
# 0.0–11.2 політ над рядками, спуск до волоті
# 11.2–12.4 волоть упритул, легке сяйво
# 12.2–13.2 перехід; 12.6 сніжинка, 13.1 логотип, 13.5 привітання, 14.0 смужка
# 12.6–15.6 сніжинка повільно обертається (3 с), далі тримаємо кадр
def frame2(t):
    frame = bgv * np.ones((1, 1, 3), np.float32)
    field_k = ease(seg(t, 0.4, 2.2)) * (1 - ease(seg(t, 12.0, 13.0)))
    if field_k > 0.01:
        lines, pos, fw = draw_field(t, field_k)
        # земля трохи темніша під горизонтом
        frame *= (1 - 0.12*field_k*np.clip((yy - 700) / 900, 0, 1))[..., None]
        glow = np.asarray(Image.fromarray((np.clip(lines, 0, 1)*255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(7)), np.float32) / 255
        frame = frame*(1 - lines[..., None]) + lines[..., None]*LINE
        frame += glow[..., None] * np.array([200, 235, 190]) * 0.35
        # сяйво волоті впритул
        tg = ease(seg(t, 10.0, 12.0)) * field_k
        if tg > 0:
            r = np.sqrt((xx-W/2)**2 + (yy-H/2)**2)
            frame += (np.exp(-(r/520)**2) * 0.16 * tg)[..., None] * np.array([255, 240, 200])
    # пил
    dfade = 0.45 * (1 - ease(seg(t, 2.0, 4.0))) + 0.25 * ease(seg(t, 2.0, 4.0))
    dfade *= 1 - ease(seg(t, 12.0, 13.0)) * 0.4
    frame += dust(t, dfade)[..., None] * np.array([230, 240, 228]) * 0.55
    # листівка злітає назустріч камері
    zk = seg(t, 0.0, 2.8)
    if zk < 1:
        s = math.exp(math.log(14) * ease(zk) ** 1.6)
        rot = 0.12 * ease(zk)
        c, s_ = math.cos(rot), math.sin(rot)
        a, b = c/s, s_/s
        tf = CARD_RGBA.transform((W, H), Image.AFFINE,
                                 (a, b, CX - a*CX - b*CY, -b, a, CY + b*CX - a*CY), resample=Image.BICUBIC)
        if s > 2: tf = tf.filter(ImageFilter.GaussianBlur(min((s-2)*0.8, 6)))
        arr = np.asarray(tf, np.float32)
        al = arr[..., 3:4] / 255 * (1 - ease(seg(t, 1.2, 2.8)))
        frame = frame*(1-al) + arr[..., :3]*al
    # спалах-перехід із волоті до листівки
    fl = math.exp(-((t - 12.55)/0.4)**2) * 0.35
    if fl > 0.01:
        r = np.sqrt((xx-W/2)**2 + (yy-H/2)**2)
        frame += (np.exp(-(r/650)**2)*fl)[..., None] * np.array([255, 245, 215])
    # фінальна листівка
    kf = eout(seg(t, 12.5, 13.5))
    if kf > 0:
        rot = 32 * (seg(t, 12.6, 15.6) - 0.12*math.sin(2*math.pi*seg(t, 12.6, 15.6))/(2*math.pi)) - 32
        fc = final_card(t, kf, rot, eout(seg(t, 13.1, 14.0)), eout(seg(t, 13.5, 14.4)), ease(seg(t, 14.0, 14.9)))
        m = kf
        frame = frame*(1-m) + fc*m + (frame - bgv)*m*0.0
    return frame

if __name__ == "__main__":
    import sys
    os.makedirs("frames2", exist_ok=True)
    only = [int(a) for a in sys.argv[1:]]
    rng_frames = only if only else range(N)
    for f in rng_frames:
        fr = frame2(f / FPS)
        Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).save(f"frames2/{f:04d}.png")
        if f % 30 == 0: print("frame", f, flush=True)
    if not only:
        n1 = int(T0 * FPS)   # кадри частини 1 лежать у frames/ (python3 render.py)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                        "-framerate", str(FPS), "-start_number", "0", "-i", "frames/%04d.png", "-frames:v", str(n1),
                        "-framerate", str(FPS), "-i", "frames2/%04d.png",
                        "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow",
                        "-movflags", "+faststart", os.path.join(HERE, "mais-christmas.mp4")], check=True)
        print("done")
