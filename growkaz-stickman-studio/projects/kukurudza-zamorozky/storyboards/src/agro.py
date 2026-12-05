"""Storyboard in the user's reference style: soft semi-realistic agro vector (gradient sky, brown soil,
thin-outlined corn), rounded panels, arrows, captions under each frame. 9 vertical 9:16 panels."""
import math, random, cairo
PW, PH = 540, 960
GY = 620

def hx(s, a=1.0):
    s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(hx(a), hx(b)))
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def lg(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *(hx(col) if isinstance(col, str) else col))
    return g
def font(c, size, bold=True): c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def text(c, s, x, y, size, col='2b2b2b', bold=True, align='l'):
    font(c, size, bold); e = c.text_extents(s); dx = {'l': 0, 'c': -e.x_advance / 2, 'r': -e.x_advance}[align]
    c.move_to(x + dx, y); c.set_source_rgba(*hx(col)); c.show_text(s); c.new_path(); return e.x_advance

# ---------- scenery ----------
def sky(c, top='9fcbe8', bot='eef6fb', y1=GY):
    c.set_source(lg(c, 0, 0, 0, y1, [(0, top), (1, bot)])); c.rectangle(0, 0, PW, y1 + 2); c.fill()
def far_field(c, gy=GY, col1='a9cf6a', col2='7fb04a'):
    c.move_to(0, gy - 70)
    for x in range(0, PW + 20, 20): c.line_to(x, gy - 70 - 8 * math.sin(x * .012) - 4 * math.sin(x * .05))
    c.line_to(PW, gy); c.line_to(0, gy); c.close_path(); c.set_source(lg(c, 0, gy - 80, 0, gy, [(0, col1), (1, col2)])); c.fill()
    for i in range(5):
        y = gy - 60 + i * 13; c.set_source_rgba(*hx('6a9a3a', .35)); c.set_line_width(2); c.move_to(0, y); c.line_to(PW, y); c.stroke()
def soil(c, gy=GY, top='8a6446', bot='5c3f2a', seed=1):
    c.set_source(lg(c, 0, gy, 0, PH, [(0, top), (1, bot)])); c.rectangle(0, gy, PW, PH - gy); c.fill()
    c.move_to(0, gy)
    for x in range(0, PW + 10, 10): c.line_to(x, gy - 3 + 3 * math.sin(x * .05))
    c.line_to(PW, gy + 6); c.line_to(0, gy + 6); c.close_path(); c.set_source_rgba(*hx('a07a58')); c.fill()
    r = random.Random(seed)
    for i in range(6):
        y = gy + 30 + i * i * 9; c.set_source_rgba(*hx('4e3523', .35)); c.set_line_width(3); c.move_to(0, y)
        for x in range(0, PW + 30, 30): c.line_to(x, y + r.uniform(-3, 3))
        c.stroke()
    for _ in range(45):
        x, y = r.uniform(0, PW), r.uniform(gy + 10, PH); s = r.uniform(2, 6) * (1 + (y - gy) / 300)
        c.save(); c.translate(x, y); c.scale(1, .6); c.arc(0, 0, s, 0, 6.3); c.restore(); c.set_source_rgba(*hx(r.choice(['a88462', '4a3220', '9b7a5c']), .8)); c.fill()
def sun(c, x, y, r=60):
    g = cairo.RadialGradient(x, y, r * .6, x, y, r * 2.6); g.add_color_stop_rgba(0, *hx('fff2b0', .8)); g.add_color_stop_rgba(1, *hx('fff2b0', 0))
    c.set_source(g); c.arc(x, y, r * 2.6, 0, 6.3); c.fill()
    for k in range(16):
        a = k / 16 * 2 * math.pi; a2 = a + .09; R0, R1 = r * 1.15, r * (1.6 if k % 2 else 1.85)
        c.move_to(x + R0 * math.cos(a - .09), y + R0 * math.sin(a - .09)); c.line_to(x + R1 * math.cos(a), y + R1 * math.sin(a)); c.line_to(x + R0 * math.cos(a2), y + R0 * math.sin(a2)); c.close_path()
        c.set_source_rgba(*hx('f7c33c', .9)); c.fill()
    g = cairo.RadialGradient(x - r * .3, y - r * .3, r * .1, x, y, r); g.add_color_stop_rgba(0, *hx('fff3a8')); g.add_color_stop_rgba(1, *hx('f5b52e'))
    c.set_source(g); c.arc(x, y, r, 0, 6.3); c.fill_preserve(); c.set_source_rgba(*hx('e09a1e')); c.set_line_width(2); c.stroke()
def frost_patches(c, xs, y, seed=3, a=.9):
    r = random.Random(seed)
    for x in xs:
        for _ in range(7):
            px, py, s = x + r.uniform(-50, 50), y + r.uniform(-8, 14), r.uniform(8, 22)
            c.save(); c.translate(px, py); c.scale(1, .4); c.arc(0, 0, s, 0, 6.3); c.restore(); c.set_source_rgba(*hx('f4f8fc', a)); c.fill()

# ---------- corn ----------
GREEN = dict(l='9ccf4a', d='3f8f2a', s='2a6a1c', rib='c6e68a')
DEAD = dict(l='c19a68', d='8a6038', s='5a3c22', rib='d8bd92')
def pal(dead): return {k: mix(GREEN[k], DEAD[k], dead) for k in GREEN}
def leaf_path(c, L, w, droop):
    c.move_to(0, -w * .35); c.curve_to(L * .35, -w * 1.15 - droop * .1, L * .72, -w * .55 + droop * .45, L, droop)
    c.curve_to(L * .7, w * .45 + droop * .6, L * .32, w * .95, 0, w * .35); c.close_path()
def leaf(c, x, y, side, ang, L, w, droop, P, frost=0., seed=0):
    c.save(); c.translate(x, y); c.scale(side, 1); c.rotate(math.radians(ang))
    leaf_path(c, L, w, droop); g = cairo.LinearGradient(0, -w, 0, w + droop * .5); g.add_color_stop_rgba(0, *P['l']); g.add_color_stop_rgba(1, *P['d'])
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*P['s']); c.set_line_width(1.8); c.stroke()
    c.move_to(0, 0); c.curve_to(L * .4, -w * .25, L * .72, droop * .4, L * .96, droop * .96); c.set_source_rgba(*P['rib'][:3], .7); c.set_line_width(1.6); c.stroke()
    if frost > 0:
        c.save(); leaf_path(c, L, w, droop); c.clip()
        tx, ty = L, droop; R = L * (.25 + .3 * frost)
        gr = cairo.RadialGradient(tx, ty, 0, tx, ty, R); gr.add_color_stop_rgba(0, 1, 1, 1, .97); gr.add_color_stop_rgba(.55, .96, .98, 1, .85 * frost); gr.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(gr); c.paint()
        r = random.Random(seed)
        for _ in range(int(26 * frost)):
            t = r.uniform(.35, 1); px = L * t; py = droop * t ** 2 + r.uniform(-w * .6, w * .6) * (1 - t * .6)
            c.arc(px, py, r.uniform(1.2, 3.2), 0, 6.3); c.set_source_rgba(1, 1, 1, .95); c.fill()
        c.restore()
    c.restore()
def plant(c, x, y, s=1., frost=0., dead=0., leaves=5, seed=0, bend=0.):
    P = pal(dead); h = 250 * s * (1 - .4 * dead); top = (x + bend * 60 * s, y - h)
    for i in range(leaves):
        side = 1 if i % 2 == 0 else -1; t = .14 + .16 * i; by = y - h * t; bx = x + bend * 60 * s * t * t
        L = (170 - 16 * i) * s; w = (17 - i) * s
        ang = (-38 - 7 * i) if dead < .5 else (-5 + 15 * dead)
        droop = L * (.28 + .1 * i / leaves + dead * .32)
        leaf(c, bx, by, side, ang, L, w, droop, P, frost, seed * 10 + i)
    c.move_to(x - 7 * s, y); c.curve_to(x - 6 * s, y - h * .5, top[0] - 3 * s, top[1] + h * .3, top[0], top[1])
    c.curve_to(top[0] + 3 * s, top[1] + h * .3, x + 6 * s, y - h * .5, x + 7 * s, y); c.close_path()
    c.set_source(lg(c, x - 7 * s, 0, x + 7 * s, 0, [(0, P['l']), (1, P['d'])])); c.fill_preserve(); c.set_source_rgba(*P['s']); c.set_line_width(1.6); c.stroke()
    leaf(c, top[0], top[1] + 14 * s, 1, -84 + bend * 50 + dead * 120, 90 * s, 9 * s, 6 * s + dead * 40 * s, P, frost, seed * 10 + 9)
    c.save(); c.translate(x, y + 2); c.scale(1, .3); c.arc(0, 0, 26 * s, 0, 6.3); c.restore(); c.set_source_rgba(*hx('4a3220', .45)); c.fill()
def rows(c, gy=GY, frost=0., dead=0., scale=1., seed=5, skip=None):
    r = random.Random(seed)
    for k, (dy, s, n) in enumerate([(18, .22, 7), (50, .3, 6), (100, .42, 5)]):
        for i in range(n):
            x = (i + .5) * PW / n + r.uniform(-12, 12) + (k % 2) * 20
            if skip and abs(x - skip) < 90 and k == 2: continue
            plant(c, x, gy + dy, s * scale, frost, dead, leaves=4, seed=r.randint(0, 99))

# ---------- props ----------
def thermo(c, x, y, h, lvl, labels):
    c.save(); c.set_source_rgba(0, 0, 0, .15); rr(c, x - 22 + 4, y + 4, 44, h, 22); c.fill()
    rr(c, x - 22, y, 44, h, 22); c.set_source(lg(c, x - 22, 0, x + 22, 0, [(0, 'ffffff'), (1, 'dfe7ee')])); c.fill_preserve(); c.set_source_rgba(*hx('7a8a99')); c.set_line_width(3); c.stroke()
    by = y + h + 18; c.arc(x, by, 38, 0, 6.3); c.set_source(lg(c, x - 38, 0, x + 38, 0, [(0, 'ffffff'), (1, 'dfe7ee')])); c.fill_preserve(); c.stroke()
    c.arc(x, by, 28, 0, 6.3); c.set_source(lg(c, x - 28, by - 28, x + 28, by + 28, [(0, '7ec3ff'), (1, '2f74c8')])); c.fill()
    ly = y + h * (1 - lvl); rr(c, x - 10, ly, 20, by - ly, 10); c.set_source(lg(c, x - 10, 0, x + 10, 0, [(0, '7ec3ff'), (1, '2f74c8')])); c.fill()
    for i, lab in enumerate(labels):
        ty = y + 40 + i * (h - 80) / max(1, len(labels) - 1); c.set_source_rgba(*hx('7a8a99')); c.set_line_width(3); c.move_to(x + 22, ty); c.line_to(x + 36, ty); c.stroke()
        text(c, lab, x + 44, ty + 11, 32, '22313f')
    c.restore()
def chip(c, s, x, y, size=30, col='2b2b2b', align='c', bg='ffffff'):
    font(c, size); e = c.text_extents(s); w = e.x_advance + size * 1.1; h = size * 1.7; x0 = {'c': x - w / 2, 'l': x, 'r': x - w}[align]
    c.set_source_rgba(0, 0, 0, .18); rr(c, x0 + 3, y + 4, w, h, h / 2.4); c.fill()
    rr(c, x0, y, w, h, h / 2.4); c.set_source_rgba(*hx(bg, .95)); c.fill_preserve(); c.set_source_rgba(*hx('9aa7b2')); c.set_line_width(1.5); c.stroke()
    text(c, s, x0 + size * .55, y + h * .68, size, col)
def magnifier(c, cx, cy, R, px, py):
    c.move_to(px, py); c.line_to(cx - R * .55, cy + R * .83); c.line_to(cx + R * .2, cy + R * .98); c.close_path(); c.set_source_rgba(1, 1, 1, .55); c.fill()
    c.save(); c.arc(cx, cy, R, 0, 6.3); c.clip(); c.set_source(lg(c, 0, cy - R, 0, cy + R, [(0, 'dcecf7'), (1, 'b9d9a0')])); c.paint()
    P = pal(0)
    for i, (dx, ang) in enumerate([(-70, -70), (-5, -82), (60, -96)]):
        leaf(c, cx + dx, cy + R + 10, 1, ang, R * 1.6, 26, 10, P, frost=.9, seed=40 + i)
    c.restore(); c.arc(cx, cy, R, 0, 6.3); c.set_source_rgba(*hx('6d7c88')); c.set_line_width(7); c.stroke()
    c.arc(cx, cy, R - 4, 0, 6.3); c.set_source_rgba(1, 1, 1, .7); c.set_line_width(2); c.stroke()
def section(c, surf=420, dry=False):
    sky(c, '9fcbe8', 'eef6fb', surf); far_field(c, surf, 'b4d47a', '8ab854')
    top = 'c9a274' if dry else '7a5236'; c.set_source(lg(c, 0, surf, 0, PH, [(0, top), (.32, top), (.33, '6a4630'), (1, '4a3020')])); c.rectangle(0, surf, PW, PH - surf); c.fill()
    c.set_source_rgba(*hx('5a3c26')); c.set_line_width(4); c.move_to(0, surf)
    for x in range(0, PW + 10, 10): c.line_to(x, surf + 3 * math.sin(x * .04))
    c.stroke(); r = random.Random(8)
    if dry:
        for i in range(9):
            x = 30 + i * 60 + r.uniform(-10, 10); c.move_to(x, surf + 2); yy = surf + 2
            for _ in range(4): yy += r.uniform(18, 34); c.line_to(x + r.uniform(-12, 12), yy)
            c.set_source_rgba(*hx('6a4a2c', .8)); c.set_line_width(2.5); c.stroke()
    else:
        for _ in range(40): c.arc(r.uniform(0, PW), r.uniform(surf + 20, surf + 170), r.uniform(2, 4), 0, 6.3); c.set_source_rgba(*hx('a8d4f0', .55)); c.fill()
    for _ in range(50):
        x, y, s = r.uniform(0, PW), r.uniform(surf + 10, PH), r.uniform(3, 9); c.save(); c.translate(x, y); c.scale(1, .6); c.arc(0, 0, s, 0, 6.3); c.restore(); c.set_source_rgba(*hx('3e2818', .5)); c.fill()
def roots(c, x, y, col='d8c8a8', n=7, L=150):
    r = random.Random(2)
    for i in range(n):
        a = math.radians(-70 + i * 140 / (n - 1)); ex, ey = x + L * math.sin(a), y + L * math.cos(a) * r.uniform(.7, 1.1)
        c.move_to(x, y); c.curve_to(x + (ex - x) * .3 + r.uniform(-15, 15), y + (ey - y) * .5, ex + r.uniform(-20, 20), ey - 30, ex, ey)
        c.set_source_rgba(*hx(col)); c.set_line_width(3); c.stroke()
def gpoint(c, x, y, ok=True):
    g = cairo.RadialGradient(x, y, 4, x, y, 46); g.add_color_stop_rgba(0, *hx('ffe066', .9)); g.add_color_stop_rgba(1, *hx('ffe066', 0)); c.set_source(g); c.arc(x, y, 46, 0, 6.3); c.fill()
    c.arc(x, y, 13, 0, 6.3); c.set_source_rgba(*hx('ffd23a')); c.fill_preserve(); c.set_source_rgba(*hx('a8781a')); c.set_line_width(2.5); c.stroke()
def bracket_label(c, x, y, lines, col='ffffff'):
    c.set_source_rgba(*hx(col)); c.set_line_width(3); c.move_to(x, y - 40); c.curve_to(x + 14, y - 40, x + 4, y, x + 20, y); c.curve_to(x + 4, y, x + 14, y + 40, x, y + 40); c.stroke()
    for i, s in enumerate(lines): text(c, s, x + 30, y - 6 + i * 36 - (len(lines) - 1) * 18 + 12, 30, col)
def clock(c, x, y, R, frac):
    c.set_source_rgba(0, 0, 0, .2); c.arc(x + 4, y + 5, R + 8, 0, 6.3); c.fill()
    c.arc(x, y, R + 8, 0, 6.3); c.set_source_rgba(*hx('3a3f46')); c.fill(); c.arc(x, y, R, 0, 6.3); c.set_source_rgba(*hx('fbfbf7')); c.fill()
    c.move_to(x, y); c.arc(x, y, R - 4, -math.pi / 2, -math.pi / 2 + frac * 2 * math.pi); c.close_path(); c.set_source_rgba(*hx('a6d98a', .85)); c.fill()
    for k in range(12):
        a = k / 12 * 2 * math.pi; c.move_to(x + (R - 14) * math.cos(a), y + (R - 14) * math.sin(a)); c.line_to(x + (R - 4) * math.cos(a), y + (R - 4) * math.sin(a))
        c.set_source_rgba(*hx('3a3f46')); c.set_line_width(4 if k % 3 == 0 else 2); c.stroke()
    for a, L, wd in [(-math.pi / 2, R * .7, 5), (-math.pi / 2 + frac * 2 * math.pi, R * .5, 7)]:
        c.move_to(x, y); c.line_to(x + L * math.cos(a), y + L * math.sin(a)); c.set_line_width(wd); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.arc(x, y, 7, 0, 6.3); c.fill()

# ---------- panels ----------
def p1(c):
    sky(c, '9ccbe9', 'f3f0dc'); sun(c, 250, 250, 52); far_field(c); soil(c); rows(c, frost=.6, skip=300)
    frost_patches(c, [300], GY + 205, a=.7); plant(c, 300, GY + 200, 1.35, frost=.75, seed=1)
    magnifier(c, 420, 150, 95, 310, 440); thermo(c, 80, 90, 360, .52, ['0°C', '−1°C'])
def p2(c):
    sky(c, '8fc6ea', 'fbf1d4'); sun(c, 130, 250, 70); far_field(c); soil(c); rows(c, frost=.35, skip=290)
    frost_patches(c, [290, 90, 460], GY + 205, a=.85); plant(c, 290, GY + 200, 1.4, frost=.45, seed=2, bend=.08)
    chip(c, 'білясті кінчики', 270, 60, 30)
def p3(c):
    sky(c, '7dbbe8', 'e6f3fb'); far_field(c); soil(c); rows(c, skip=270); plant(c, 270, GY + 200, 1.5, seed=3)
    chip(c, 'відновлюються ✓', 270, 60, 30, '2f7d1f')
def p4(c):
    sky(c, '9fb4c6', 'e8eef2'); far_field(c, GY, 'cfe0dc', 'b6cdc6'); soil(c, top='8a7a70', bot='5e5048')
    c.set_source_rgba(1, 1, 1, .55); c.rectangle(0, GY, PW, PH - GY); c.fill()
    frost_patches(c, [60, 180, 300, 420, 520], GY + 40, seed=4); frost_patches(c, [100, 260, 440], GY + 160, seed=6); frost_patches(c, [60, 230, 380, 500], GY + 290, seed=7)
    rows(c, frost=1, skip=None, scale=1.25); plant(c, 330, GY + 230, 1.15, frost=1, seed=44)
    r = random.Random(9)
    for _ in range(140): c.arc(r.uniform(0, PW), r.uniform(0, PH), r.uniform(1, 3), 0, 6.3); c.set_source_rgba(1, 1, 1, .8); c.fill()
    c.set_source(lg(c, 0, 0, 0, PH, [(0, (1, 1, 1, .0)), (.5, (1, 1, 1, .25)), (1, (1, 1, 1, .05))])); c.paint()
    thermo(c, 80, 90, 360, .3, ['−2°C', '−3°C'])
def p5(c):
    sky(c, 'a8cde6', 'eef4f6'); far_field(c, GY, 'b8c98a', '98ad62'); soil(c); rows(c, dead=.85, skip=270)
    plant(c, 270, GY + 200, 1.5, dead=1, seed=5, bend=.25); chip(c, 'надземна частина гине', 270, 60, 28, 'b0302a')
def p6(c):
    section(c, 420, dry=False); gx, gy = 250, 520
    plant(c, gx, 420, .55, leaves=2, seed=6); c.move_to(gx, 420); c.line_to(gx, gy); c.set_source_rgba(*hx('e8f0c8')); c.set_line_width(7); c.stroke()
    roots(c, gx, gy + 10); gpoint(c, gx, gy); bracket_label(c, gx + 50, gy, ['точка росту', 'під ґрунтом'])
    chip(c, 'до 5 листків', 270, 60, 30)
    text(c, 'вологий шар', 24, 470, 26, 'd8ecff')
def p7(c):
    sky(c, '7dbbe8', 'e6f3fb'); far_field(c); soil(c); rows(c, skip=270); plant(c, 270, GY + 200, 1.5, seed=7)
    for i, (x, y) in enumerate([(130, 500), (410, 470)]):
        c.set_source_rgba(*hx('4fa83a', .9)); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(x, y, 36, math.pi * .9, math.pi * 2.1); c.stroke()
        c.move_to(x + 36, y + 2); c.line_to(x + 48, y - 18); c.move_to(x + 36, y + 2); c.line_to(x + 18, y - 10); c.stroke()
    chip(c, 'за тиждень ✓', 270, 60, 30, '2f7d1f')
def p8(c):
    section(c, 420, dry=True); gx = 270; gy = 392
    roots(c, gx, 424, col='c9b08a', L=170); plant(c, gx, 424, 1.25, dead=1, seed=8, bend=.2); gpoint(c, gx, gy)
    c.set_source_rgba(*hx('d63a2f')); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for a, b in [((gx - 26, gy - 26), (gx + 26, gy + 26)), ((gx + 26, gy - 26), (gx - 26, gy + 26))]: c.move_to(*a); c.line_to(*b); c.stroke()
    text(c, 'сухий шар', 360, 520, 28, '5a3c22'); chip(c, 'сходи гинуть', 270, 60, 30, 'b0302a')
def p9(c):
    sky(c, '8fc6ea', 'eef6fb'); far_field(c); soil(c)
    for i, x in enumerate([60, 150, 240]): plant(c, x, GY + 130 + (i % 2) * 30, .45, leaves=4, seed=20 + i)
    c.set_source_rgba(1, 1, 1, .9); c.set_line_width(3); c.set_dash([14, 10]); c.move_to(300, 330); c.line_to(300, PH - 30); c.stroke(); c.set_dash([])
    for i, x in enumerate([350, 420, 490]): plant(c, x, GY + 150 + (i % 2) * 30, .8, leaves=6, seed=30 + i)
    clock(c, 120, 150, 85, .2); chip(c, '+2–3 тижні', 230, 90, 30, '2b2b2b', 'l')
    chip(c, 'врожай −10–20 %', 270, 830, 34, 'b0302a')

CAPS = ["1. Нетривалі заморозки (0…−1 °C): пошкодження кінчиків листя.",
        "2. Злегка білясте забарвлення на кінчиках та згинах.",
        "3. Рослини швидко відновлюються.",
        "4. Весняні заморозки (до −2…−3 °C): знищення надземної частини.",
        "5. Надземна частина гине.",
        "6. Якщо точка росту нижче ґрунту (до фази 5 листків)…",
        "7. …рослини відростають протягом тижня.",
        "8. Якщо точка росту вище ґрунту / в сухому шарі — сходи гинуть повністю.",
        "9. Наслідки: повільний ріст, вегетація довша на 2–3 тижні, зниження врожаю на 10–20 %."]
TC = ["0:03", "0:07", "0:16", "0:20", "0:20", "0:27", "0:27", "0:37", "0:45"]

def wrap(c, s, width, size):
    font(c, size, False); out, cur = [], ""
    for wd in s.split():
        t = (cur + " " + wd).strip()
        if c.text_extents(t).x_advance > width and cur: out.append(cur); cur = wd
        else: cur = t
    return out + [cur]
def arrow(c, x, y):
    c.move_to(x, y - 16); c.line_to(x + 30, y - 16); c.line_to(x + 30, y - 34); c.line_to(x + 62, y); c.line_to(x + 30, y + 34); c.line_to(x + 30, y + 16); c.line_to(x, y + 16); c.close_path()
    c.set_source_rgba(*hx('1e1e1e')); c.fill()

if __name__ == "__main__":
    M, G, TOP, CAPH, RG = 70, 110, 190, 190, 50
    SW = 2 * M + 3 * PW + 2 * G; SH = TOP + 3 * (PH + CAPH + RG) + 30
    S = cairo.ImageSurface(cairo.FORMAT_RGB24, SW, SH); c = cairo.Context(S); c.set_source_rgb(1, 1, 1); c.paint()
    text(c, "РОЗКАДРОВКА: ЗАМОРОЗКИ І КУКУРУДЗА", SW / 2, 110, 76, '111111', align='c')
    text(c, "стиль: м'яка агро-ілюстрація · 9 кадрів 9:16", SW / 2, 160, 30, '6a7480', bold=False, align='c')
    for i, fn in enumerate([p1, p2, p3, p4, p5, p6, p7, p8, p9]):
        col, row = i % 3, i // 3; x = M + col * (PW + G); y = TOP + row * (PH + CAPH + RG)
        c.save(); c.set_source_rgba(0, 0, 0, .12); rr(c, x + 5, y + 7, PW, PH, 26); c.fill()
        rr(c, x, y, PW, PH, 26); c.clip(); c.translate(x, y); fn(c); c.restore()
        rr(c, x, y, PW, PH, 26); c.set_source_rgba(*hx('2a2a2a')); c.set_line_width(4); c.stroke()
        if col < 2: arrow(c, x + PW + 24, y + PH / 2)
        text(c, TC[i], x + PW - 6, y + PH + 46, 26, '8a94a0', bold=False, align='r')
        for k, ln in enumerate(wrap(c, CAPS[i], PW - 90, 34)): text(c, ln, x + 4, y + PH + 46 + k * 44, 34, '1e1e1e', bold=False)
    S.write_to_png("../07_agro_reference.png"); print("ok", SW, SH)
