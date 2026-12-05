"""Storyboard: pixel-story-video style, vertical 216x384 canvas upscaled x2.5."""
import sys, math, random
sys.path.insert(0, "/home/user/https-claude.ai-connect-github/.claude/skills/pixel-story-video/scripts")
import engine as E
from PIL import Image, ImageDraw
from sb_common import sheet

E.W, E.H = 216, 384
W, H = E.W, E.H
SK = {"night": E.sky_grad((10, 12, 34), (44, 50, 100)), "dawn": E.sky_grad((90, 110, 190), (255, 196, 140)),
      "day": E.sky_grad((58, 118, 214), (176, 220, 246))}
K = (24, 20, 28); GY = 250
GREEN, GREEN_D, GREEN_L, FROST, DEAD = (70, 170, 60), (40, 120, 44), (130, 220, 90), (236, 246, 255), (96, 70, 50)

def farmer(d, x, y, pose="idle", fr=0):
    """original farmer: red cap, orange shirt, blue overalls, feet at (x,y)."""
    skin, cap, shirt, ov = (236, 190, 150), (210, 50, 40), (232, 110, 50), (60, 90, 170)
    d.rectangle([x - 5, y - 9, x - 1, y], fill=K); d.rectangle([x + 1, y - 9, x + 5, y], fill=K)
    d.rectangle([x - 4, y - 9, x - 2, y - 1], fill=ov); d.rectangle([x + 2, y - 9, x + 4, y - 1], fill=ov)
    d.rectangle([x - 6, y - 20, x + 6, y - 8], fill=K); d.rectangle([x - 5, y - 19, x + 5, y - 9], fill=shirt); d.rectangle([x - 4, y - 15, x + 4, y - 9], fill=ov)
    up = pose in ("cheer",); sad = pose == "sad"
    for sx in (-1, 1):
        ay = y - 24 if up else y - 12
        d.rectangle([x + sx * 7 - 1, min(ay, y - 19), x + sx * 7 + 1, max(ay, y - 19) if up else y - 12], fill=K)
        d.rectangle([x + sx * 7, (ay if up else y - 18), x + sx * 7, (y - 19 if up else y - 13)], fill=shirt)
    d.rectangle([x - 6, y - 30, x + 6, y - 19], fill=K); d.rectangle([x - 5, y - 29, x + 5, y - 20], fill=skin)
    d.rectangle([x - 6, y - 32, x + 6, y - 27], fill=K); d.rectangle([x - 5, y - 31, x + 5, y - 28], fill=cap); d.rectangle([x + 4, y - 28, x + 9, y - 27], fill=cap)
    ey = y - 25; d.point((x - 2, ey), fill=K); d.point((x + 2, ey), fill=K)
    if pose == "cheer": d.line([x - 2, y - 22, x + 2, y - 22], fill=(160, 60, 60)); d.point((x - 3, y - 23), fill=(160, 60, 60)); d.point((x + 3, y - 23), fill=(160, 60, 60))
    elif sad: d.line([x - 2, y - 22, x + 2, y - 22], fill=K); d.point((x - 3, y - 21), fill=K); d.point((x + 3, y - 21), fill=K)
    else: d.line([x - 1, y - 22, x + 1, y - 22], fill=K)

def sprout(d, x, y, s=1, frost=0., dead=0., regrow=0., leaves=4):
    col = E.mixc(GREEN, DEAD, dead); dk = E.mixc(GREEN_D, (60, 44, 34), dead)
    h = int((8 + 4 * leaves) * s * (1 - 0.45 * dead))
    d.rectangle([x - s, y - h, x + s, y], fill=dk)
    for i in range(leaves):
        side = -1 if i % 2 else 1; by = y - int(h * (0.3 + 0.17 * i)); L = int((14 - i) * s)
        droop = int(dead * 10 * s)
        pts = [(x, by), (x + side * L // 2, by - 4 * s + droop // 2), (x + side * L, by - 2 * s + droop)]
        d.line(pts, fill=K, width=max(3, 3 * s)); d.line(pts, fill=col, width=max(1, 2 * s - 1))
        if frost > 0:
            (mx, my), (tx, ty) = pts[1], pts[2]; k = 1 - 0.8 * frost
            d.line([(mx + (tx - mx) * k, my + (ty - my) * k), (tx, ty)], fill=FROST, width=max(1, 2 * s - 1))
    if regrow > 0:
        rh = int(16 * s * regrow); d.rectangle([x, y - rh, x + s, y], fill=GREEN_L)
        d.line([(x, y - rh + 3 * s), (x - 7 * s, y - rh - 2 * s)], fill=GREEN_L, width=2 * s); d.line([(x, y - rh + 6 * s), (x + 7 * s, y - rh + s)], fill=GREEN_L, width=2 * s)

def thermo(d, x, y, h, val):
    d.rectangle([x - 6, y - h, x + 6, y], fill=K); d.rectangle([x - 4, y - h + 2, x + 4, y - 2], fill=(220, 230, 240))
    d.ellipse([x - 9, y - 4, x + 9, y + 14], fill=K); c = (90, 170, 255) if val <= 0 else (240, 120, 60)
    d.ellipse([x - 7, y - 2, x + 7, y + 12], fill=c)
    lv = int((val + 5) / 10 * (h - 6)); d.rectangle([x - 2, y - lv, x + 2, y], fill=c)
    for v in range(-5, 6, 5):
        ty = y - int((v + 5) / 10 * (h - 6)); d.line([x + 7, ty, x + 11, ty], fill=(230, 230, 240)); d.text((x + 13, ty - 5), f"{v:+d}°" if v else "0°", font=E.F8, fill=(240, 240, 250))

def base(mood, snow=True, t=0):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); img.alpha_composite(SK[mood]); d = ImageDraw.Draw(img)
    if mood == "night":
        for x, y, b in E.STARS: d.point((x % W, y * 1.4), fill=(255, 255, 220))
        d.ellipse([160, 40, 180, 60], fill=(250, 244, 210)); d.ellipse([166, 38, 184, 56], fill=(26, 28, 60))
    if mood == "dawn": d.ellipse([150, 160, 196, 206], fill=(255, 224, 150))
    hill = {"night": (30, 36, 64), "dawn": (150, 120, 140), "day": (130, 170, 140)}[mood]
    d.polygon([(0, H)] + [(x, GY - 26 - 10 * abs(math.sin(x * .03))) for x in range(0, W + 6, 6)] + [(W, H)], fill=hill)
    g = {"night": ((40, 52, 60), (28, 36, 44)), "dawn": ((120, 140, 70), (90, 70, 56)), "day": ((88, 176, 64), (110, 80, 56))}[mood]
    d.rectangle([0, GY, W, H], fill=g[1]); d.rectangle([0, GY, W, GY + 3], fill=g[0])
    for yy in range(GY + 10, H, 14): d.line([0, yy, W, yy], fill=E.clampc(tuple(c * .85 for c in g[1])))
    if mood == "night": d.rectangle([0, GY - 1, W, GY + 1], fill=FROST)
    if snow and mood == "night":
        r = random.Random(3)
        for _ in range(90): d.point((r.uniform(0, W), r.uniform(0, H)), fill=(240, 244, 255))
    return img, d

def p1():
    img, d = base("night")
    for i in range(4): sprout(d, 28 + i * 54, GY + 26 + (i % 2) * 10, 2, frost=1)
    E.caption(d, "ЗАМОРОЗКИ?", 1, y=110, col=(170, 220, 255)); return img
def p2():
    img, d = base("night"); thermo(d, 70, GY - 30, 140, -1); E.put(img, farmer, "idle", 0, 160, GY + 30, s=2, flip=True)
    d = ImageDraw.Draw(img); E.tag(d, W // 2, 60, "0 … -1 °C", "night", 1, font=E.F16); return img
def p3():
    img, d = base("night", snow=True)
    sprout(d, 108, GY + 60, 4, frost=0.8, leaves=4)
    E.tag(d, 60, 120, "КІНЧИКИ", "plain", 1); E.tag(d, 160, 175, "ЗГИН", "plain", 1)
    E.caption(d, "БІЛЯСТІ", 1, y=40, col=(236, 246, 255)); return img
def p4():
    img, d = base("dawn", snow=False)
    for i in range(3): sprout(d, 95 + i * 45, GY + 18 + (i % 2) * 6, 2, frost=0.15)
    E.put(img, farmer, "cheer", 0, 40, GY + 30, s=2); d = ImageDraw.Draw(img)
    E.tag(d, W // 2, 70, "ЛИСТЯ ВІДНОВЛЮЄТЬСЯ", "done", 1); return img
def p5():
    img, d = base("night")
    for i in range(4): sprout(d, 30 + i * 52, GY + 20 + (i % 2) * 8, 2, frost=0.5, dead=1)
    E.caption(d, "-2…-3 °C", 1, y=70, col=(255, 90, 80)); E.tag(d, W // 2, 140, "НАДЗЕМНА ЧАСТИНА", "bad", 1); return img
def soil(d, dry=False, gp_y=0):
    sy = 150; d.rectangle([0, sy, W, H], fill=(90, 64, 46)); d.rectangle([0, sy, W, sy + 3], fill=(120, 150, 70))
    lay = (230, 150, 70) if dry else (60, 110, 190)
    d.rectangle([0, sy + 4, W, sy + 90], fill=E.mixc((90, 64, 46), lay, .45))
    r = random.Random(4)
    for _ in range(40):
        x, y = r.uniform(0, W), r.uniform(sy + 6, sy + 88)
        if dry: d.line([x, y, x + r.uniform(-6, 6), y + 6], fill=(60, 40, 30))
        else: d.point((x, y), fill=(160, 210, 255))
    d.rectangle([107, sy - 70, 109, sy + 130], fill=(60, 130, 50))
    for i in range(4): s = 1 if i % 2 else -1; by = sy - 20 - i * 14; d.line([(108, by), (108 + s * 22, by - 10)], fill=GREEN, width=3)
    for a in range(-3, 4): d.line([(108, sy + 130), (108 + a * 9, sy + 150)], fill=(200, 180, 150))
    gy = sy + gp_y; d.rectangle([102, gy - 6, 114, gy + 6], fill=K); d.rectangle([104, gy - 4, 112, gy + 4], fill=(255, 214, 70))
    return sy, gy
def p6():
    img, d = base("day", snow=False); sy, gy = soil(d, dry=False, gp_y=30)
    E.tag(d, 160, gy, "ТОЧКА РОСТУ", "done", 1); E.tag(d, 50, sy + 70, "ВОЛОГИЙ ШАР", "plain", 1)
    E.tag(d, W // 2, 40, "ДО 5 ЛИСТКІВ", "plain", 1); E.caption(d, "+7 ДНІВ", 1, y=330, col=(140, 230, 120)); return img
def p7():
    img, d = base("day", snow=False); sy, gy = soil(d, dry=True, gp_y=-24)
    E.tag(d, 165, gy, "НАД ҐРУНТОМ", "bad", 1); E.tag(d, 50, sy + 70, "СУХИЙ ШАР", "bad", 1)
    E.caption(d, "ГИНУТЬ", 1, y=330, col=(255, 90, 80)); return img
def p8():
    img, d = base("day", snow=False)
    sprout(d, 60, GY + 10, 4, leaves=5); sprout(d, 160, GY + 10, 2, leaves=4, dead=0.25)
    E.tag(d, 60, 60, "НОРМА", "done", 1); E.tag(d, 160, 140, "ПІСЛЯ МОРОЗУ", "plain", 1)
    E.tag(d, W // 2, 300, "+2–3 ТИЖНІ", "lock", 1, font=E.F16); E.caption(d, "-10–20 %", 1, y=330, col=(255, 90, 80)); return img

panels = [p().convert("RGB").resize((540, 960), Image.NEAREST) for p in (p1, p2, p3, p4, p5, p6, p7, p8)]
sheet(panels, "2 · Pixel Story (піксель-арт)", "Ретро-платформер: полотно 216×384 ×2.5, дизерингові небеса, спливаючі бирки з травичкою, великі обведені титри. Рушій: pixel-story-video.", "../02_pixel.png", bg=(22, 18, 30))
