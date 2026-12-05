"""Storyboard: documentary master-prompt style (dark teal texture, aged paper & photos, red pins/threads)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from sb_common import sheet
W, H = 540, 960
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"; SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RED, INK, PAPER, TEAL = (178, 38, 38), (40, 34, 30), (226, 214, 186), (18, 52, 56)
F = lambda p, s: ImageFont.truetype(p, s)

def teal_bg(seed=1):
    r = random.Random(seed); im = Image.new("RGB", (W, H), TEAL)
    n = Image.effect_noise((W // 3, H // 3), 40).resize((W, H), Image.BICUBIC).convert("RGB"); im = Image.blend(im, Image.composite(Image.new("RGB", (W, H), (8, 30, 34)), Image.new("RGB", (W, H), (34, 80, 84)), n.convert("L")), .55)
    fine = Image.effect_noise((W, H), 18).convert("RGB"); im = Image.blend(im, fine, .06)
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-120, -80, W + 120, H + 80], fill=255); v = v.filter(ImageFilter.GaussianBlur(90))
    return Image.composite(im, Image.new("RGB", (W, H), (4, 14, 16)), v)
def aged(w, h, base=PAPER, seed=2):
    im = Image.new("RGB", (w, h), base); n = Image.effect_noise((w, h), 26).convert("RGB"); im = Image.blend(im, n, .08)
    e = Image.new("L", (w, h), 0); ImageDraw.Draw(e).rectangle([0, 0, w, h], outline=255, width=max(6, w // 30)); e = e.filter(ImageFilter.GaussianBlur(w // 25))
    im = Image.composite(Image.new("RGB", (w, h), (150, 120, 80)), im, e.point(lambda x: int(x * .6)))
    r = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(6): x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(10, 40); d.ellipse([x, y, x + s, y + s * .7], fill=(205, 186, 150))
    return im
def place(bg, card, x, y, rot=0, shadow=True):
    c = card.convert("RGBA").rotate(rot, expand=True, resample=Image.BICUBIC)
    if shadow:
        sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.putalpha(c.split()[3].point(lambda a: int(a * .55))); sh = sh.filter(ImageFilter.GaussianBlur(10))
        bg.paste(Image.new("RGB", c.size, (0, 0, 0)), (int(x + 8), int(y + 12)), sh.split()[3])
    bg.paste(c, (int(x), int(y)), c)
def pin(d, x, y): d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=RED, outline=(90, 10, 10), width=2); d.ellipse([x - 4, y - 5, x, y - 1], fill=(240, 150, 150))
def thread(d, a, b): d.line([a, b], fill=RED, width=3)
def label(d, s):
    w = d.textlength(s, font=F(SANS, 14)) + 18; d.rectangle([20, 22, 20 + w, 48], fill=(10, 26, 28), outline=(140, 170, 168), width=1); d.text((29, 27), s, font=F(SANS, 14), fill=(190, 214, 210))
def title(d, s, y, size=40, col=(236, 226, 200)): d.text((W / 2, y), s, font=F(SERIF, size), fill=col, anchor="mm")
def sepia(img): g = ImageOps.grayscale(img); return ImageOps.colorize(g, (40, 28, 18), (232, 214, 178))
def field_photo(w, h, frost=1., dead=0., leaf_close=False):
    im = Image.new("RGB", (w, h), (120, 130, 140)); d = ImageDraw.Draw(im)
    for i in range(h // 2): c = int(70 + 90 * i / (h / 2)); d.line([0, i, w, i], fill=(c, c + 6, c + 14))
    d.rectangle([0, h // 2, w, h], fill=(80, 70, 60))
    for i in range(6): y = h // 2 + 10 + i * i * 6; d.line([0, y, w, y], fill=(60, 52, 44), width=2)
    if leaf_close:
        d.polygon([(10, h - 10), (w * .55, h * .45), (w - 20, h * .12), (w * .62, h * .5), (40, h - 10)], fill=(90, 120, 80))
        d.polygon([(w - 20, h * .12), (w * .78, h * .3), (w * .84, h * .28)], fill=(245, 245, 250)); d.ellipse([w * .4 - 12, h * .56 - 8, w * .4 + 12, h * .56 + 8], fill=(240, 240, 245))
    else:
        for k in range(5):
            x, y = 30 + k * (w - 60) / 4, h * .62 + (k % 2) * 16; hh = 60 * (1 - .4 * dead); col = (int(100 - 30 * dead), int(120 - 50 * dead), int(80 - 30 * dead))
            d.line([x, y, x + dead * 10, y - hh], fill=col, width=4)
            for j in range(4):
                sd = -1 if j % 2 else 1; by = y - hh * (.3 + .2 * j); tip = (x + sd * 34, by - 6 + dead * 26)
                d.line([(x, by), tip], fill=col, width=4)
                if frost: d.line([(x + sd * 22, by - 4 + dead * 16), tip], fill=(245, 245, 250), width=4)
    return im
def photo(w, h, inner, seed=3, sep=True):
    card = aged(w, h, (238, 232, 214), seed); p = inner(w - 30, h - 70); p = sepia(p) if sep else Image.blend(p, sepia(p), .55)
    card.paste(p, (15, 15)); return card

def m1():
    bg = teal_bg(1); d = ImageDraw.Draw(bg); place(bg, photo(400, 470, lambda w, h: field_photo(w, h, 1)), 70, 260, -3); d = ImageDraw.Draw(bg); pin(d, 270, 268)
    title(d, "ЗАМОРОЗКИ", 140, 50); title(d, "Наскільки вони згубні для кукурудзи?", 196, 20, (190, 210, 206)); label(d, "ІЛЮСТРАТИВНА РЕКОНСТРУКЦІЯ"); return bg
def chart(w, h, low=-1, color=RED):
    p = aged(w, h, seed=5); d = ImageDraw.Draw(p); x0, x1, y0, y1 = 50, w - 60, 60, h - 60
    zero = y0 + (y1 - y0) * .5; d.line([x0, zero, x1, zero], fill=INK, width=2); d.text((x0 - 10, zero), "0°", font=F(SERIF_R, 18), fill=INK, anchor="rm")
    d.line([x0, y0, x0, y1], fill=INK, width=2); pts = [(x0 + (x1 - x0) * k / 10, zero - (6 - 9 * math.sin(min(k, 6) / 6 * math.pi / 2)) * 14 + (0 if k < 6 else (k - 6) * 0)) for k in range(11)]
    pts = [(x, min(y, zero - low * 14 * -1) if False else y) for x, y in pts]; ymin = zero - low * 14 * -1
    pts = [(x, zero - ((6 - (6 - low) * math.sin(min(i, 6) / 6 * math.pi / 2)) if i <= 6 else low) * 14) for i, (x, _) in enumerate(pts)]
    d.line(pts, fill=(40, 60, 110), width=4); lx, ly = pts[6]; d.ellipse([lx - 26, ly - 26, lx + 26, ly + 26], outline=color, width=4)
    for i, s in enumerate(["вечір", "ніч", "світанок"]): d.text((x0 + (x1 - x0) * i / 2, y1 + 20), s, font=F(SERIF_R, 16), fill=INK, anchor="mm")
    return p
def m2():
    bg = teal_bg(2); place(bg, chart(420, 420, -1), 60, 300, 2); d = ImageDraw.Draw(bg); pin(d, 270, 306)
    title(d, "0 … −1 °C", 170, 54); title(d, "нетривалий заморозок", 226, 20, (190, 210, 206)); label(d, "СХЕМА"); return bg
def m3():
    bg = teal_bg(3); place(bg, photo(420, 520, lambda w, h: field_photo(w, h, leaf_close=True), sep=False), 60, 220, 3); d = ImageDraw.Draw(bg)
    d.ellipse([360, 250, 470, 350], outline=RED, width=4); d.ellipse([180, 440, 270, 520], outline=RED, width=4); pin(d, 270, 228)
    title(d, "кінчики листків · згин", 140, 26); title(d, "злегка білясте забарвлення", 800, 22, (236, 226, 200)); label(d, "ІЛЮСТРАТИВНА РЕКОНСТРУКЦІЯ"); return bg
def m4():
    bg = teal_bg(4); strip = aged(480, 300, seed=7); d = ImageDraw.Draw(strip); d.line([30, 150, 450, 150], fill=INK, width=3)
    for i, (s, c) in enumerate([("заморозок", (220, 230, 240)), ("ранок", (240, 210, 140)), ("кілька днів", (120, 170, 90))]):
        x = 70 + i * 170; d.ellipse([x - 16, 134, x + 16, 166], fill=c, outline=INK, width=2); d.text((x, 200), s, font=F(SERIF_R, 18), fill=INK, anchor="mm")
        lc = [(170, 180, 170), (140, 160, 120), (80, 140, 70)][i]; d.polygon([(x - 40, 110), (x, 70), (x + 40, 60), (x + 4, 90)], fill=lc)
        if i == 0: d.polygon([(x + 40, 60), (x + 22, 72), (x + 26, 64)], fill=(250, 250, 255))
    place(bg, strip, 30, 380, -1); d = ImageDraw.Draw(bg); pin(d, 270, 384)
    title(d, "листя відновлюється", 230, 30); label(d, "ТАЙМЛАЙН"); return bg
def m5():
    bg = teal_bg(5); place(bg, photo(380, 450, lambda w, h: field_photo(w, h, .5, dead=1)), 40, 300, -4)
    note = aged(240, 130, seed=9); nd = ImageDraw.Draw(note); nd.text((120, 50), "−2…−3 °C", font=F(SERIF, 28), fill=RED, anchor="mm"); nd.text((120, 92), "і нижче", font=F(SERIF_R, 18), fill=INK, anchor="mm")
    place(bg, note, 270, 120, 5); d = ImageDraw.Draw(bg); pin(d, 230, 310); pin(d, 400, 128); thread(d, (230, 310), (400, 128))
    title(d, "надземна частина гине", 830, 24); label(d, "ІЛЮСТРАТИВНА РЕКОНСТРУКЦІЯ"); return bg
def section(w, h, gp_up, dry):
    p = aged(w, h, seed=11); d = ImageDraw.Draw(p); sy = h * .42
    d.rectangle([20, sy, w - 20, sy + 170], fill=(214, 170, 120) if dry else (170, 190, 214))
    if dry:
        for i in range(7): x = 40 + i * 55; d.line([(x, sy), (x + 10, sy + 50), (x + 2, sy + 90)], fill=INK, width=2)
    d.line([20, sy, w - 20, sy], fill=INK, width=3); cx = w / 2; d.line([cx, sy - 170, cx, sy + 220], fill=INK, width=3)
    for i in range(4): sd = -1 if i % 2 else 1; by = sy - 40 - i * 32; d.line([(cx, by), (cx + sd * 80, by - 26)], fill=INK, width=3)
    for a in range(-3, 4): d.line([(cx, sy + 220), (cx + a * 22, sy + 270)], fill=INK, width=2)
    gy = sy + (-50 if gp_up else 60); d.ellipse([cx - 12, gy - 12, cx + 12, gy + 12], fill=(220, 170, 40), outline=INK, width=2)
    d.text((40, sy + 150), "сухий шар" if dry else "вологий шар", font=F(SERIF_R, 20), fill=INK); d.text((40, sy - 26), "поверхня ґрунту", font=F(SERIF_R, 16), fill=INK)
    return p, (cx, gy)
def m6():
    bg = teal_bg(6); p, (gx, gy) = section(440, 600, False, False); place(bg, p, 50, 200, 1); d = ImageDraw.Draw(bg); pin(d, 270, 206)
    title(d, "точка росту — під ґрунтом", 120, 26); title(d, "до 5 листків → відростають за тиждень", 860, 19, (236, 226, 200)); label(d, "СХЕМА"); return bg
def m7():
    bg = teal_bg(7); p, (gx, gy) = section(440, 600, True, True); place(bg, p, 50, 200, -1); d = ImageDraw.Draw(bg)
    d.ellipse([50 + gx - 40, 200 + gy - 36, 50 + gx + 40, 200 + gy + 44], outline=RED, width=4); pin(d, 270, 206)
    note = aged(190, 90, seed=13); ImageDraw.Draw(note).text((95, 45), "сходи гинуть", font=F(SERIF, 22), fill=RED, anchor="mm"); place(bg, note, 330, 820, -4)
    d = ImageDraw.Draw(bg); pin(d, 420, 828); thread(d, (50 + gx + 40, 200 + gy), (420, 828))
    title(d, "конус наростання — вище", 120, 26); label(d, "СХЕМА"); return bg
def m8():
    bg = teal_bg(8); p = aged(460, 640, seed=15); d = ImageDraw.Draw(p)
    d.text((230, 50), "вегетація", font=F(SERIF, 26), fill=INK, anchor="mm"); d.rectangle([30, 100, 330, 130], fill=(110, 140, 100)); d.rectangle([330, 100, 430, 130], fill=RED)
    d.text((380, 165), "+2–3 тижні", font=F(SERIF, 22), fill=RED, anchor="mm")
    d.text((230, 270), "врожай", font=F(SERIF, 26), fill=INK, anchor="mm")
    for i, (v, c, s) in enumerate([(1, (110, 140, 100), "без пошкоджень"), (.85, (180, 120, 60), "після заморозку")]):
        hh = 240 * v; x = 110 + i * 170; d.rectangle([x, 560 - hh, x + 90, 560], fill=c); d.text((x + 45, 590), s, font=F(SERIF_R, 16), fill=INK, anchor="mm")
    d.text((330, 300), "−10–20 %", font=F(SERIF, 28), fill=RED, anchor="mm")
    place(bg, p, 40, 180, 1); dd = ImageDraw.Draw(bg); pin(dd, 270, 186); title(dd, "наслідки", 110, 34); label(dd, "СХЕМА"); return bg

panels = [f() for f in (m1, m2, m3, m4, m5, m6, m7, m8)]
sheet(panels, "6 · Documentary (архівна документалка)", "Темно-бірюзова текстура, зістарений папір і фото, стримані червоні шпильки та нитки; кожен кадр позначено типом візуалу. Майстер-промпт: documentary-script.", "../06_documentary.png", bg=(8, 22, 24), acc=(214, 84, 70))
