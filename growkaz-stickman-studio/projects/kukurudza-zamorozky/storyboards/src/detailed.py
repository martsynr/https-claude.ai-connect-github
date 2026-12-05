"""Storyboard: detailed-animation2 style (thick outlines, flat two-tone shading, moody light), 540x960 panels."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from sb_common import sheet

W, H, SS = 540, 960, 3
OUT = "#1a1410"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def shade(c, k=.72):
    r, g, b = hexrgb(c) if isinstance(c, str) else c; return (int(r * k), int(g * k), int(b * min(1, k * 1.08)))
class Pen:
    def __init__(s, bg):
        s.im = Image.new("RGB", (W * SS, H * SS), bg); s.d = ImageDraw.Draw(s.im)
    def poly(s, pts, fill, w=3): s.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill, outline=OUT if w else None, width=int(w * SS))
    def ell(s, box, fill, w=3): s.d.ellipse([v * SS for v in box], fill=fill, outline=OUT if w else None, width=int(w * SS))
    def line(s, pts, fill, w): s.d.line([(x * SS, y * SS) for x, y in pts], fill=fill, width=int(w * SS), joint="curve")
    def rect(s, box, fill, w=3): s.poly([(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])], fill, w)
    def text(s, xy, t, size, fill, font=SANS, anchor="mm"): s.d.text((xy[0] * SS, xy[1] * SS), t, font=ImageFont.truetype(font, int(size * SS)), fill=fill, anchor=anchor)
    def glow(s, x, y, r, col, a=.5):
        g = Image.new("L", (W * SS, H * SS), 0); ImageDraw.Draw(g).ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=int(255 * a))
        g = g.filter(ImageFilter.GaussianBlur(r * SS * .45)); s.im = Image.composite(Image.new("RGB", s.im.size, col), s.im, g); s.d = ImageDraw.Draw(s.im)
    def done(s, grade=None, vig=.55, blur_bg=None):
        im = s.im.resize((W, H), Image.LANCZOS)
        if grade: im = Image.blend(im, Image.new("RGB", (W, H), grade[0]), grade[1])
        v = Image.new("L", (W // 4, H // 4), 0); ImageDraw.Draw(v).ellipse([-W // 16, -H // 16, W // 4 + W // 16, H // 4 + H // 16], fill=255)
        v = v.filter(ImageFilter.GaussianBlur(14)).resize((W, H)); im = Image.composite(im, Image.blend(im, Image.new("RGB", (W, H), "#0b0806"), vig), v)
        n = Image.effect_noise((W // 2, H // 2), 10).resize((W, H)).convert("RGB"); return Image.blend(im, n, .03)

GY = 640
def sky(p, top, bot, n=12):
    for i in range(n):
        k = i / (n - 1); c = tuple(int(a + (b - a) * k) for a, b in zip(hexrgb(top), hexrgb(bot)))
        p.rect((0, i * GY / n, W, (i + 1) * GY / n + 1), c, 0)
def field(p, ground="#2a2a33", rows=True):
    p.poly([(0, GY - 40), (140, GY - 70), (300, GY - 50), (420, GY - 80), (W, GY - 55), (W, GY), (0, GY)], shade(ground, .8), 2)
    p.rect((0, GY, W, H), ground, 2)
    for i in range(6): y = GY + 20 + i * i * 12; p.line([(0, y), (W, y)], shade(ground, .78), 3)
def sprout(p, x, y, s=1., frost=0., dead=0., col="#5a9a3c"):
    c = tuple(int(a + (b - a) * dead) for a, b in zip(hexrgb(col), hexrgb("#5a4030")))
    h = 90 * s * (1 - .4 * dead); p.poly([(x - 4 * s, y), (x + 4 * s, y), (x + 3 * s, y - h), (x - 3 * s, y - h)], shade(c, .8), 2)
    for i in range(4):
        sd = -1 if i % 2 else 1; by = y - h * (.3 + .2 * i); L = (70 - 10 * i) * s; dr = dead * 50 * s
        tip = (x + sd * L, by - 10 * s + dr); mid = (x + sd * L * .5, by - 22 * s + dr * .4)
        p.poly([(x, by + 6 * s), mid, tip, (x + sd * L * .55, by - 8 * s + dr * .5), (x, by - 4 * s)], c, 2)
        p.poly([(x, by + 6 * s), (x + sd * L * .55, by - 8 * s + dr * .5), tip, (x + sd * L * .5, by - 2 * s + dr * .45)], shade(c), 0)
        if frost: ft = (mid[0] + (tip[0] - mid[0]) * (1 - frost * .7), mid[1] + (tip[1] - mid[1]) * (1 - frost * .7)); p.poly([ft, tip, (tip[0] - sd * 6 * s, tip[1] + 6 * s)], "#eef5ff", 1.5)
def farmer_chibi(p, cx, base, mood="smile", col="#c8452e"):
    y = base; p.poly([(cx - 38, y - 120), (cx + 38, y - 120), (cx + 42, y - 30), (cx - 42, y - 30)], col)
    p.poly([(cx - 4, y - 120), (cx + 38, y - 120), (cx + 42, y - 30), (cx + 2, y - 30)], shade(col), 0)
    p.poly([(cx - 36, y - 30), (cx - 6, y - 30), (cx - 8, y), (cx - 34, y)], "#3f5a8a"); p.poly([(cx + 6, y - 30), (cx + 36, y - 30), (cx + 34, y), (cx + 8, y)], "#3f5a8a")
    p.ell((cx - 66, y - 250, cx + 66, y - 112), "#f1c9a0"); p.ell((cx - 66, y - 250, cx + 66, y - 112), None, 3)
    p.d.chord([(cx - 70) * SS, (y - 262) * SS, (cx + 70) * SS, (y - 170) * SS], 180, 360, fill="#b83a2a", outline=OUT, width=3 * SS)
    p.poly([(cx + 40, y - 214), (cx + 100, y - 210), (cx + 96, y - 198), (cx + 40, y - 200)], "#b83a2a")
    for ex in (cx - 26, cx + 26): p.ell((ex - 9, y - 196, ex + 9, y - 174), OUT, 1); p.ell((ex - 4, y - 193, ex + 1, y - 188), "white", 0)
    if mood == "smile": p.d.arc([(cx - 14) * SS, (y - 165) * SS, (cx + 14) * SS, (y - 145) * SS], 20, 160, fill=OUT, width=3 * SS)
    else: p.d.arc([(cx - 14) * SS, (y - 152) * SS, (cx + 14) * SS, (y - 134) * SS], 200, 340, fill=OUT, width=3 * SS)

def d1():
    p = Pen("#08080c"); sky(p, "#0a1020", "#1a2540"); field(p, "#1e2430")
    for i in range(4): sprout(p, 80 + i * 130, GY + 60 + (i % 2) * 20, .8, frost=1)
    im = p.done(vig=.6); dk = Image.blend(im, Image.new("RGB", (W, H), "#000"), .55); p2 = Pen("#000"); p2.im = dk.resize((W * SS, H * SS)); p2.d = ImageDraw.Draw(p2.im)
    p2.ell((W / 2 - 22, 330, W / 2 + 22, 374), "#c9a86a", 2)
    for a in range(6): r = math.radians(a * 60); p2.line([(W / 2, 352), (W / 2 + 16 * math.cos(r), 352 + 16 * math.sin(r))], OUT, 2)
    p2.text((W / 2, 420), "Р О З Д І Л   I", 22, "#c9a86a", SERIF); p2.text((W / 2, 480), "Холодна ніч", 52, "#efe3c8", SERIF)
    p2.text((W / 2, 540), "Наскільки згубні заморозки?", 22, "#a89878", SERIF)
    return p2.done(vig=.3)
def tag(p, s):
    p.rect((W - 24 - 10 * len(s), 26, W - 20, 54), "#efe3c8", 2); p.text((W - 22 - 5 * len(s), 40), s, 13, OUT)
def d2():
    p = Pen("#121a2e"); sky(p, "#0d1424", "#1e2a48"); p.glow(110, 170, 120, (242, 176, 74), .55)
    p.rect((96, 140, 124, 160), "#f2b04a", 2); p.rect((106, 160, 114, H), "#2a2a33", 2); field(p, "#1f2733")
    p.rect((300, 160, 380, 820), "#6b4a2e", 3); p.rect((340, 160, 380, 820), shade("#6b4a2e"), 0)
    p.rect((318, 220, 362, 700), "#e8e2d0", 3); p.ell((316, 650, 364, 698), "#4fa0ff", 3); p.rect((334, 520, 346, 660), "#4fa0ff", 0)
    for i, v in enumerate(["+5", "0", "-5"]): y = 260 + i * 200; p.line([(362, y), (378, y)], OUT, 2); p.text((410, y), v + "°", 22, "#efe3c8")
    p.text((W / 2, 880), "0 · −1 °C", 64, "#efe3c8", SERIF); tag(p, "ПОЛЕ · НІЧ")
    return p.done()
def d3():
    p = Pen("#1a2030"); p.glow(270, 380, 360, (120, 150, 200), .35)
    sk, skd = "#f1c9a0", shade("#f1c9a0", .8)
    p.poly([(-20, 980), (140, 700), (230, 690), (260, 760), (120, 1000)], sk, 4); p.poly([(120, 1000), (260, 760), (230, 690), (210, 760), (90, 1000)], skd, 0)
    for i in range(3): p.ell((220 + i * 6, 660 + i * 34, 270 + i * 6, 700 + i * 34), sk, 3)
    p.poly([(250, 700), (330, 520), (470, 300), (510, 280), (440, 380), (340, 560), (270, 720)], "#5a9a3c", 4)
    p.poly([(270, 720), (340, 560), (440, 380), (510, 280), (470, 330), (300, 640)], shade("#5a9a3c"), 0)
    p.poly([(440, 380), (510, 280), (470, 300), (430, 360)], "#eef5ff", 3)
    for x, y in [(360, 500), (375, 520), (350, 530)]: p.ell((x - 12, y - 8, x + 12, y + 8), "#eef5ff", 2)
    p.text((W / 2, 150), "БІЛЯСТІ КІНЧИКИ", 34, "#efe3c8", SERIF); p.text((W / 2, 195), "і плями на згині", 24, "#a8b0c8", SERIF)
    return p.done()
def d4():
    p = Pen("#000"); sky(p, "#6b3e8a", "#f08a4b"); p.glow(400, 470, 140, (255, 210, 120), .7); p.ell((350, 420, 450, 520), "#ffd88a", 3)
    field(p, "#4a3a2c"); p.poly([(40, GY - 10), (40, 470), (110, 410), (180, 470), (180, GY - 10)], "#8a5e34", 3); p.rect((90, 520, 130, GY - 10), "#f2b04a", 3)
    for i in range(3): sprout(p, 280 + i * 90, GY + 70 + (i % 2) * 20, .9, frost=.1)
    farmer_chibi(p, 150, 900, "smile"); p.text((W / 2, 80), "ЛИСТЯ ВІДНОВЛЮЄТЬСЯ", 30, "#fff2d8", SERIF)
    return p.done(vig=.45)
def d5():
    p = Pen("#07070a"); p.poly([(200, 0), (340, 0), (520, 760), (20, 760)], "#1e2232", 0); p.glow(270, 640, 230, (120, 140, 200), .35)
    p.rect((0, 700, W, H), "#121218", 2)
    for i in range(3): sprout(p, 140 + i * 130, 760, 1.1, frost=.6, dead=1)
    p.text((W / 2, 260), "−3 °C", 120, "#b3262e", SERIF)
    return p.done(vig=.7)
def desk(p):
    p.rect((0, 0, W, H), "#5a3a24", 0)
    for i in range(10): p.line([(0, i * 100 + 30), (W, i * 100 + 10)], shade("#5a3a24", .85), 3)
def polaroid(p, x, y, w, h, rot, draw):
    sub = Pen("#f3ecd8"); sub.im = Image.new("RGB", (int(w * SS), int(h * SS)), "#f3ecd8"); sub.d = ImageDraw.Draw(sub.im)
    sub.d.rectangle([12 * SS, 12 * SS, (w - 12) * SS, (h - 60) * SS], fill="#2a3a4a"); draw(sub, w, h)
    sub.d.rectangle([0, 0, w * SS - 1, h * SS - 1], outline=OUT, width=3 * SS)
    im = sub.im.rotate(rot, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0)) if False else sub.im.convert("RGBA").rotate(rot, expand=True, resample=Image.BICUBIC)
    p.im.paste(im, (int(x * SS), int(y * SS)), im); p.d = ImageDraw.Draw(p.im)
def soil_photo(gp_up, dry):
    def f(s, w, h):
        sy = (h - 60) * .45; s.d.rectangle([12 * SS, sy * SS, (w - 12) * SS, (h - 60) * SS], fill=(160, 110, 60) if dry else (70, 90, 120))
        if dry:
            for i in range(6): x = 30 + i * 40; s.d.line([(x * SS, sy * SS), ((x + 10) * SS, (sy + 60) * SS)], fill=OUT, width=2 * SS)
        s.d.line([(w / 2 * SS, (sy - 90) * SS), (w / 2 * SS, (h - 80) * SS)], fill=(110, 170, 80), width=5 * SS)
        gy = sy + (-30 if gp_up else 40); s.d.ellipse([(w / 2 - 12) * SS, (gy - 12) * SS, (w / 2 + 12) * SS, (gy + 12) * SS], fill="#ffd34a", outline=OUT, width=2 * SS)
        s.d.text((w / 2 * SS, (h - 30) * SS), "сухий шар" if dry else "вологий шар", font=ImageFont.truetype(SERIF, 20 * SS), fill=OUT, anchor="mm")
    return f
def d6():
    p = Pen("#000"); desk(p); p.glow(270, 420, 300, (255, 200, 120), .3)
    polaroid(p, 70, 180, 300, 380, 6, soil_photo(False, False)); p.ell((205, 170, 225, 190), "#b3262e", 2)
    p.rect((300, 600, 500, 860), "#efe3c8", 3); p.text((400, 650), "ДО 5", 30, OUT, SERIF); p.text((400, 700), "ЛИСТКІВ", 26, OUT, SERIF); p.text((400, 790), "7 днів", 40, "#2e6a2e", SERIF)
    p.text((W / 2, 80), "ТОЧКА РОСТУ — ПІД ҐРУНТОМ", 24, "#efe3c8", SERIF)
    return p.done()
def d7():
    p = Pen("#000"); desk(p); p.glow(270, 420, 300, (255, 200, 120), .25)
    polaroid(p, 110, 200, 300, 380, -5, soil_photo(True, True)); p.ell((250, 190, 270, 210), "#b3262e", 2)
    st = Image.new("RGBA", (360 * SS, 110 * SS), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rectangle([4 * SS, 4 * SS, 356 * SS, 106 * SS], outline="#b3262e", width=8 * SS); sd.text((180 * SS, 55 * SS), "ЗАГИНУЛИ", font=ImageFont.truetype(SERIF, 54 * SS), fill="#b3262e", anchor="mm")
    st = st.rotate(14, expand=True, resample=Image.BICUBIC); p.im.paste(st, (90 * SS, 560 * SS), st); p.d = ImageDraw.Draw(p.im)
    p.text((W / 2, 80), "КОНУС НАРОСТАННЯ — ВИЩЕ", 24, "#efe3c8", SERIF)
    return p.done()
def d8():
    p = Pen("#000"); sky(p, "#3a2a40", "#c07a50"); field(p, "#3a2e26")
    im = p.im.filter(ImageFilter.GaussianBlur(8 * SS)); p.im = im; p.d = ImageDraw.Draw(p.im)
    cx, y = 270, 960; sk = "#e9bf94"
    p.poly([(cx - 200, y), (cx - 170, y - 260), (cx + 170, y - 260), (cx + 200, y)], "#c8452e", 4); p.poly([(cx + 10, y - 260), (cx + 170, y - 260), (cx + 200, y), (cx + 20, y)], shade("#c8452e"), 0)
    p.poly([(cx - 40, y - 300), (cx + 40, y - 300), (cx + 44, y - 250), (cx - 44, y - 250)], sk, 3)
    p.poly([(cx - 90, y - 470), (cx + 90, y - 470), (cx + 85, y - 330), (cx + 30, y - 280), (cx - 30, y - 280), (cx - 85, y - 330)], sk, 4)
    p.poly([(cx + 20, y - 470), (cx + 90, y - 470), (cx + 85, y - 330), (cx + 30, y - 280), (cx + 10, y - 290)], shade(sk, .82), 0)
    p.poly([(cx - 100, y - 470), (cx - 92, y - 540), (cx + 92, y - 540), (cx + 100, y - 470)], "#b83a2a", 4); p.poly([(cx + 60, y - 480), (cx + 160, y - 470), (cx + 150, y - 452), (cx + 60, y - 458)], "#b83a2a", 3)
    for ex in (cx - 40, cx + 40): p.line([(ex - 18, y - 420), (ex + 18, y - 410 if ex < cx else y - 420)], OUT, 4); p.line([(ex - 14, y - 395), (ex + 14, y - 395)], OUT, 5)
    p.line([(cx, y - 390), (cx - 8, y - 350), (cx + 4, y - 345)], OUT, 3); p.line([(cx - 26, y - 315), (cx + 26, y - 318)], OUT, 4)
    p.rect((40, 90, 250, 300), "#efe3c8", 3); p.rect((40, 90, 250, 130), "#b3262e", 3); p.text((145, 110), "ВЕГЕТАЦІЯ", 18, "#efe3c8")
    p.text((145, 210), "+2–3", 64, OUT, SERIF); p.text((145, 270), "тижні", 26, OUT, SERIF)
    p.text((395, 200), "−10–20 %", 52, "#ffd34a", SERIF); p.text((395, 250), "врожаю", 26, "#efe3c8", SERIF)
    return p.done()

panels = [f() for f in (d1, d2, d3, d4, d5, d6, d7, d8)]
sheet(panels, "3 · Detailed Animation2 (контурна cel-анімація)", "Товсті темні контури, двотонові тіні, атмосферне світло, заставки розділів, предметні вставки й штампи. Рушій: detailed-animation2.", "../03_detailed_animation.png", bg=(20, 16, 12), acc=(230, 196, 130))
