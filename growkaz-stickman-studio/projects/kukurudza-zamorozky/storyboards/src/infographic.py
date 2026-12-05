"""Storyboard: infographics-by-kaz style (outline-free flat vector), 540x960 panels via pycairo."""
import sys, math, io
sys.path.insert(0, "/home/user/https-claude.ai-connect-github/.claude/skills/infographics-by-kaz/scripts")
import cairo, kit
kit.W, kit.H = 540, 960
from kit import hexc, fill, rrect, poly, lin, text, glow, vignette, shadow, chip, neon_card, callout, stamp, iso_paper, slate, panel_card, sky, hills, particles, back_out
from flatpeople import draw_flat
from PIL import Image
from sb_common import sheet
W, H = 540, 960
FARMER = dict(skin='#d9a27a', hair='#3a2a1e', top='#d64a33', pants='#3d4f7a', shoes='#2a2a2a', hat='cap', hat_col='#c23a2a', facial='stubble', beard='#3a2a1e', seed=2)
GY = 650

def surf(fn):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s); fn(ctx); vignette(ctx)
    buf = io.BytesIO(); s.write_to_png(buf); buf.seek(0); return Image.open(buf).convert("RGB")
def ground(ctx, c='7a5a3e', c2='5e4430'):
    lin(ctx, 0, GY, 0, H, [(0, c), (1, c2)]); ctx.rectangle(0, GY, W, H - GY); ctx.fill()
    for i in range(7): y = GY + 18 + i * i * 7; ctx.rectangle(0, y, W, 3); fill(ctx, hexc(c2, .5))
def sprout(ctx, x, y, s=1, frost=0, dead=0, green='4fae4a'):
    g = hexc(green); dk = hexc('6b4a32'); c = tuple(a + (b - a) * dead for a, b in zip(g, dk)); cd = tuple(v * .78 for v in c[:3]) + (1,)
    h = 80 * s * (1 - .4 * dead); ctx.rectangle(x - 3 * s, y - h, 6 * s, h); fill(ctx, cd)
    for i in range(4):
        sd = -1 if i % 2 else 1; by = y - h * (.3 + .2 * i); L = (64 - 9 * i) * s; dr = dead * 40 * s
        ctx.move_to(x, by); ctx.curve_to(x + sd * L * .4, by - 26 * s + dr * .3, x + sd * L * .8, by - 14 * s + dr, x + sd * L, by - 4 * s + dr)
        ctx.curve_to(x + sd * L * .7, by - 4 * s + dr, x + sd * L * .3, by - 6 * s, x, by + 8 * s); ctx.close_path(); fill(ctx, c if i % 2 else cd)
        if frost: ctx.arc(x + sd * L * .92, by - 6 * s + dr, 9 * s * frost, 0, 6.3); fill(ctx, hexc('f2f8ff', .95))

def i1(ctx):
    sky(ctx, '27406e', '8fb0d8'); hills(ctx, GY - 40, '4a6488', seed=2, amp=70); hills(ctx, GY, '3a5070', seed=5, amp=40); ground(ctx, '4a4a5a', '34343f')
    ctx.rectangle(0, GY - 4, W, 10); fill(ctx, hexc('eef4ff', .7))
    for i in range(4): sprout(ctx, 60 + i * 140, GY + 40 + (i % 2) * 20, 1, frost=1)
    draw_flat(ctx, 300, 1180, 2.6, 0, FARMER, dict(mouth='frown', brow=-0.5, look=(-.3, .2), la=(35, -110), ra=(8, 10)))
    particles(ctx, 1.0, n=70, a=.85); callout(ctx, 24, 40, 'Холодний ранок', 'Заморозки', 1, icon='place')
def i2(ctx):
    sky(ctx, '1d2e52', '5a7aa8'); hills(ctx, GY, '33496e', seed=3, amp=50); ground(ctx, '3c3f4e', '2c2e3a')
    cx, top, bot = 200, 220, 760
    rrect(ctx, cx - 34, top, 68, bot - top, 34); fill(ctx, hexc('e8eef6')); ctx.arc(cx, bot + 20, 56, 0, 6.3); fill(ctx, hexc('4fa0ff'))
    lv = top + (bot - top) * .58; rrect(ctx, cx - 16, lv, 32, bot - lv + 10, 16); fill(ctx, hexc('4fa0ff'))
    for i, v in enumerate(['+5°', '0°', '−5°']): y = top + 40 + i * (bot - top - 80) / 2; ctx.rectangle(cx + 40, y - 2, 26, 4); fill(ctx, hexc('ffffff', .8)); text(ctx, v, cx + 110, y, 30, hexc('ffffff'))
    chip(ctx, '0 … −1 °C', 380, 140, 1, size=34); sprout(ctx, 420, GY + 60, 1.2, frost=.5)
def i3(ctx):
    slate(ctx); ctx.save(); iso_paper(ctx, 270, 470, 380, 380, 'fbf7ee')
    ctx.move_to(-150, 150); ctx.curve_to(-40, 20, 60, -80, 160, -150); ctx.curve_to(80, -40, 0, 60, -150, 170); ctx.close_path(); fill(ctx, hexc('4fae4a'))
    ctx.arc(130, -128, 38, 0, 6.3); fill(ctx, hexc('f2f8ff')); ctx.arc(-20, 40, 24, 0, 6.3); fill(ctx, hexc('f2f8ff', .9)); ctx.restore()
    chip(ctx, 'КІНЧИКИ', 400, 250, 1); chip(ctx, 'ЗГИН', 160, 640, 1); text(ctx, 'БІЛЯСТІ ПЛЯМИ', W / 2, 110, 40, hexc('ffffff'))
def i4(ctx):
    sky(ctx, '7fc8ee', 'fff0d0'); glow(ctx, 420, 260, 220, 1, (1, .9, .6)); ctx.arc(420, 260, 60, 0, 6.3); fill(ctx, hexc('ffe9a8'))
    hills(ctx, GY - 30, 'a9c45a', seed=2, amp=60); hills(ctx, GY, '8aa83a', seed=5, amp=40); ground(ctx)
    for i in range(3): sprout(ctx, 330 + i * 80, GY + 50 + (i % 2) * 20, 1.1)
    draw_flat(ctx, 150, 1120, 2.4, 0, FARMER, dict(mouth='grin', look=(.4, 0), la=(55, -50), ra=(8, 10)))
    chip(ctx, 'ВІДНОВЛЮЄТЬСЯ ✓', W / 2, 120, 1, size=30)
def i5(ctx): neon_card(ctx, 1.4, ['АЛЕ ЯКЩО', '−2…−3 °C'])
def diagram(ctx, w, gp, dry):
    sy = -40; ctx.rectangle(-w / 2 + 20, sy, w - 40, 260); fill(ctx, hexc('c98a4a' if dry else '6f8fc8', .55)); ctx.rectangle(-w / 2 + 20, sy - 4, w - 40, 6); fill(ctx, hexc('5e4430'))
    if dry:
        for i in range(6): x = -w / 2 + 50 + i * 60; poly(ctx, [(x, sy), (x + 10, sy + 40), (x + 4, sy + 80), (x - 4, sy + 40)]); fill(ctx, hexc('5e4430', .7))
    ctx.rectangle(-4, sy - 140, 8, 360); fill(ctx, hexc('4fae4a'))
    for i in range(4): sd = -1 if i % 2 else 1; by = sy - 30 - i * 26; poly(ctx, [(0, by), (sd * 70, by - 26), (sd * 76, by - 18), (0, by + 8)]); fill(ctx, hexc('4fae4a'))
    gy = sy + gp; glow(ctx, 0, gy, 60, 1, (1, .85, .3)); ctx.arc(0, gy, 16, 0, 6.3); fill(ctx, hexc('ffc93a'))
def i6(ctx):
    sky(ctx, 'dff1fb', 'b8dff2')
    if panel_card(ctx, 40, 120, 460, 720, 'ВОЛОГИЙ ШАР', '3a6fd1', 1):
        diagram(ctx, 460, 60, False); text(ctx, 'точка росту під ґрунтом', 0, 270, 22, hexc('2b2b33')); ctx.restore()
    chip(ctx, 'ДО 5 ЛИСТКІВ', 150, 170 + 700, 1, size=24); chip(ctx, '7 ДНІВ ✓', 410, 870, 1, size=24)
def i7(ctx):
    sky(ctx, 'fbe6dc', 'f3c9b8')
    if panel_card(ctx, 40, 120, 460, 720, 'СУХИЙ ШАР / ВИЩЕ', 'c94a3a', 1):
        diagram(ctx, 460, -60, True); text(ctx, 'точка росту над ґрунтом', 0, 270, 22, hexc('2b2b33')); ctx.restore()
    stamp(ctx, 270, 870, 'ГИНУТЬ', 1, size=44)
def i8(ctx):
    sky(ctx, 'e8e4f6', 'cfc8ee')
    if panel_card(ctx, 40, 90, 460, 330, 'ВЕГЕТАЦІЯ', '7a4fbf', 1):
        rrect(ctx, -190, -10, 300, 40, 20); fill(ctx, hexc('8a8fd8')); rrect(ctx, 90, -10, 100, 40, 20); fill(ctx, hexc('c94a3a'))
        text(ctx, '+2–3 ТИЖНІ', 0, 90, 44, hexc('c94a3a')); ctx.restore()
    if panel_card(ctx, 40, 470, 460, 400, 'ВРОЖАЙ', 'e08a2a', 1):
        for i, (v, c) in enumerate([(1, '4fae4a'), (.85, 'e08a2a')]):
            h = 170 * v; rrect(ctx, -120 + i * 150, 120 - h, 90, h, 8); fill(ctx, hexc(c))
        text(ctx, 'норма', -75, 145, 20, hexc('3a3f4a'), bold=False); text(ctx, 'після', 75, 145, 20, hexc('3a3f4a'), bold=False)
        text(ctx, '−10–20 %', 0, -90, 40, hexc('c94a3a')); ctx.restore()

panels = [surf(f) for f in (i1, i2, i3, i4, i5, i6, i7, i8)]
sheet(panels, "4 · Infographics by Kaz (плоска інфографіка)", "Плоский вектор без контурів, реалістичні пропорції, фіолетові неонові картки на поворотах, інфо-панелі, ізометричні документи. Рушій: infographics-by-kaz.", "../04_infographics.png", bg=(30, 24, 48), acc=(255, 120, 210))
