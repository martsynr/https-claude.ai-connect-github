"""Animated 9:16 video in the soft agro-illustration style (same drawing kit as storyboards/src/agro.py).
Scenes are cut on the original shot boundaries so build/mix.wav (voice+music+sfx) stays in sync.
Usage: python3 render_agro.py [--preview t1,t2,...] [--workers 4]"""
import sys, os, math, json, random, subprocess, argparse
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PROJ, "storyboards", "src"))
import cairo
import agro as A
from agro import hx, lg, rr, text, chip, plant, rows, sky, far_field, soil, sun, thermo, frost_patches, section, roots, gpoint, bracket_label, clock, GY
PW, PH, SC, FPS, DUR = 540, 960, 2, 24, 57.5

def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return ss((t - a) / (b - a))
def backout(x):
    x = cl(x); s = 1.9; x -= 1; return x * x * ((s + 1) * x + s) + 1
def popscale(c, t, t0, x, y, dur=.4):
    k = backout((t - t0) / dur) if t >= t0 else 0.; c.translate(x, y); c.scale(max(k, 1e-3), max(k, 1e-3)); c.translate(-x, -y); return k > 0
def pchip(c, t, t0, s, x, y, size=30, col='2b2b2b'):
    if t < t0: return
    c.save(); popscale(c, t, t0, x, y + size * .85); chip(c, s, x, y, size, col); c.restore()
def mixc(a, b, k): return tuple(p + (q - p) * k for p, q in zip(hx(a), hx(b)))
def skyk(c, top1, bot1, top2, bot2, k, y1=GY):
    c.set_source(lg(c, 0, 0, 0, y1, [(0, mixc(top1, top2, k)), (1, mixc(bot1, bot2, k))])); c.rectangle(0, 0, PW, y1 + 2); c.fill()
def snow(c, t, n=110, seed=1, a=.85, speed=60):
    r = random.Random(seed)
    for _ in range(n):
        x0, y0, s, v = r.uniform(0, PW), r.uniform(0, PH), r.uniform(1, 3.2), r.uniform(.6, 1.4)
        y = (y0 + t * speed * v) % PH; x = (x0 + 14 * math.sin(t * .8 * v + x0)) % PW
        c.arc(x, y, s, 0, 6.3); c.set_source_rgba(1, 1, 1, a); c.fill()
def sway(c, t, x, y, amp=1.6, ph=0.):
    c.translate(x, y); c.rotate(math.radians(amp * math.sin(t * 1.3 + ph))); c.translate(-x, -y)
def splant(c, t, x, y, s, **kw):
    c.save(); sway(c, t, x, y, ph=x * .01); plant(c, x, y, s, **kw); c.restore()
def zoom(c, k, cx=PW / 2, cy=PH / 2): c.translate(cx, cy); c.scale(k, k); c.translate(-cx, -cy)
def card(c, x, y, w, h, r=24):
    c.set_source_rgba(0, 0, 0, .18); rr(c, x + 4, y + 6, w, h, r); c.fill(); rr(c, x, y, w, h, r); c.set_source_rgba(1, 1, 1, .96); c.fill_preserve()
    c.set_source_rgba(*hx('9aa7b2')); c.set_line_width(2); c.stroke()

# ---------------- scenes (absolute t) ----------------
def s_intro(c, t):                     # 0 – 2.95
    zoom(c, 1.0 + .05 * seg(t, 0, 3)); skyk(c, '2d4c78', '8fa9c4', '9fb4c6', 'e8eef2', seg(t, 0, 3)); far_field(c, GY, 'b6cdc6', '8faea4'); soil(c, top='7a6a60', bot='4e4038')
    f = .25 + .6 * seg(t, 0, 2.5); rows(c, frost=f, skip=270); frost_patches(c, [270, 90, 450], GY + 205, a=.6 * f); splant(c, t, 270, GY + 200, 1.4, frost=f, seed=1)
    snow(c, t, 70, a=.7)
    if t > .2:
        c.save(); popscale(c, t, .2, PW / 2, 150, .5); card(c, 60, 90, 420, 150); text(c, 'ЗАМОРОЗКИ', PW / 2, 160, 50, '1d4f8a', align='c'); text(c, 'і кукурудза', PW / 2, 210, 30, '4a5a68', False, 'c'); c.restore()
    pchip(c, t, 1.4, 'наскільки згубні?', PW / 2, 280, 30, 'b0302a')
def s_thermo(c, t):                    # 2.95 – 7.15
    k = seg(t, 3, 7); zoom(c, 1.02 + .04 * k); skyk(c, '9ccbe9', 'f3f0dc', '8fb8dc', 'e8eef2', .4); sun(c, 250, 330 - 40 * k, 46); far_field(c); soil(c)
    f = .1 + .55 * seg(t, 5, 7); rows(c, frost=f, skip=300); frost_patches(c, [300], GY + 205, a=.7 * f); splant(c, t, 300, GY + 200, 1.35, frost=f, seed=1)
    lvl = .85 - .33 * seg(t, 3.4, 5.8); thermo(c, 80, 90, 360, lvl, ['0°C', '−1°C']); pchip(c, t, 5.0, '0 … −1 °C', 360, 120, 40, '1d4f8a')
    pchip(c, t, 4.2, 'нетривалі', 360, 210, 26)
def s_tips(c, t):                      # 7.15 – 12.2
    k = seg(t, 7.15, 12.2); zoom(c, 1.06 + .1 * k, 300, 520); sky(c, '9ccbe9', 'f3f0dc'); sun(c, 250, 280, 46); far_field(c); soil(c)
    rows(c, frost=.65, skip=300); frost_patches(c, [300], GY + 205, a=.7); splant(c, t, 300, GY + 200, 1.35, frost=.75, seed=1)
    if t > 8.0:
        c.save(); popscale(c, t, 8.0, 420, 180, .5); A.magnifier(c, 420, 170, 100, 330, 430); c.restore()
    pchip(c, t, 8.2, 'кінчики листків', 200, 300, 28)
    if t > 11.5:
        a = seg(t, 11.5, 12.0); c.set_source_rgba(*hx('d63a2f', a)); c.set_line_width(5); c.arc(205, 600, 46 + 10 * (1 - a), 0, 6.3); c.stroke(); pchip(c, t, 11.6, 'згин', 120, 520, 26)
def s_white(c, t):                     # 12.2 – 15.95
    k = seg(t, 12.2, 15.95); zoom(c, 1.04 - .03 * k); skyk(c, '9ccbe9', 'f3f0dc', '8fc6ea', 'fbf1d4', k); sun(c, 150, 420 - 160 * k, 60); far_field(c); soil(c)
    rows(c, frost=.5, skip=290); frost_patches(c, [290, 90, 460], GY + 205, a=.85); splant(c, t, 290, GY + 200, 1.45, frost=.5 + .15 * seg(t, 14.6, 15.4), seed=2, bend=.08)
    pchip(c, t, 14.7, 'злегка білясте забарвлення', PW / 2, 60, 26)
def s_recover(c, t):                   # 15.95 – 19.85
    k = seg(t, 16.0, 19.0); zoom(c, 1.0 + .04 * k); skyk(c, '8fc6ea', 'fbf1d4', '7dbbe8', 'e6f3fb', k); sun(c, 150, 260 - 60 * k, 60); far_field(c); soil(c)
    f = .5 * (1 - k); rows(c, frost=f, skip=270); frost_patches(c, [270, 90, 460], GY + 205, a=.85 * (1 - k)); splant(c, t, 270, GY + 200, 1.45 + .08 * k, frost=f, seed=3, bend=.08 * (1 - k))
    pchip(c, t, 16.6, 'за короткий час', PW / 2, 60, 26); pchip(c, t, 18.5, 'листя відновлюється ✓', PW / 2, 130, 30, '2f7d1f')
def s_hardfrost(c, t):                 # 19.85 – 23.75
    k = seg(t, 19.9, 23.0); zoom(c, 1.0 + .05 * k); skyk(c, '7dbbe8', 'e6f3fb', '8fa3b6', 'e0e8ee', k); far_field(c, GY, A.mix('a9cf6a', 'cfe0dc', k)[:3] and 'b9d6b0', 'a5c4b6'); soil(c, top='847060', bot='584a40')
    c.set_source_rgba(1, 1, 1, .5 * k); c.rectangle(0, GY, PW, PH - GY); c.fill()
    frost_patches(c, [60, 180, 300, 420, 520], GY + 40, seed=4, a=.9 * k); frost_patches(c, [100, 260, 440], GY + 160, seed=6, a=.9 * k)
    rows(c, frost=k, scale=1.25, skip=330); splant(c, t, 330, GY + 230, 1.2, frost=k, seed=44); snow(c, t, 140, a=.85 * k + .1, speed=90)
    thermo(c, 80, 90, 360, .6 - .35 * seg(t, 20.5, 22.5), ['−2°C', '−3°C']); pchip(c, t, 21.4, '−2…−3 °C', 360, 120, 40, '1d4f8a'); pchip(c, t, 23.0, 'і нижче', 360, 210, 26)
def s_dies(c, t):                      # 23.75 – 26.6
    k = seg(t, 24.0, 26.0); zoom(c, 1.03 + .05 * seg(t, 23.75, 26.6)); skyk(c, '8fa3b6', 'e0e8ee', 'a8cde6', 'eef4f6', k)
    far_field(c, GY, 'b8c98a', '98ad62'); soil(c); c.set_source_rgba(1, 1, 1, .5 * (1 - k)); c.rectangle(0, GY, PW, PH - GY); c.fill()
    rows(c, frost=1 - k, dead=.85 * k, skip=270); splant(c, t, 270, GY + 200, 1.45, frost=1 - k, dead=k, seed=5, bend=.25 * k)
    pchip(c, t, 25.1, 'надземна частина гине', PW / 2, 60, 28, 'b0302a')
def s_under(c, t):                     # 26.6 – 32.35
    k = seg(t, 26.6, 27.6); sky(c, '9fcbe8', '9fcbe8', PH); c.translate(0, 260 * (1 - k)); section(c, 420, dry=False); gx, gy = 250, 520
    plant(c, gx, 420, .55, dead=1, leaves=2, seed=6); c.move_to(gx, 420); c.line_to(gx, gy); c.set_source_rgba(*hx('e8f0c8')); c.set_line_width(7); c.stroke(); roots(c, gx, gy + 10)
    if t > 27.9:
        c.save(); popscale(c, t, 27.9, gx, gy, .5); gpoint(c, gx, gy); c.restore()
        g = .5 + .5 * math.sin(t * 5); c.set_source_rgba(*hx('ffe066', .35 * g)); c.arc(gx, gy, 60, 0, 6.3); c.fill()
    if t > 28.3: c.save(); c.push_group(); bracket_label(c, gx + 50, gy, ['точка росту', 'під ґрунтом']); c.pop_group_to_source(); c.paint_with_alpha(seg(t, 28.3, 28.8)); c.restore()
    if t > 29.3:
        a = seg(t, 29.3, 29.8); c.set_source_rgba(1, 1, 1, a); c.set_line_width(3); c.set_dash([10, 8]); c.move_to(0, 420); c.line_to(PW, 420); c.stroke(); c.set_dash([])
        pchip(c, t, 30.1, 'рівень ґрунту', 400, 360, 22)
    pchip(c, t, 31.3, 'вологий шар', 140, 660, 26, '1d4f8a')
def s_five(c, t):                      # 32.35 – 34.35
    section(c, 420, dry=False); gx, gy = 250, 520
    plant(c, gx, 420, .55, dead=1, leaves=2, seed=6); c.move_to(gx, 420); c.line_to(gx, gy); c.set_source_rgba(*hx('e8f0c8')); c.set_line_width(7); c.stroke(); roots(c, gx, gy + 10); gpoint(c, gx, gy)
    card(c, 50, 80, 440, 230); text(c, 'до фази', PW / 2, 135, 28, '4a5a68', False, 'c')
    n = int(cl((t - 32.6) / .25, 0, 5))
    for i in range(5):
        x = 105 + i * 82; on = i < n; c.save(); c.translate(x, 230); c.rotate(-.5)
        A.leaf_path(c, 60, 12, 6); c.set_source_rgba(*hx('6fb83a' if on else 'dfe6d8')); c.fill(); c.restore()
    m = max(n, 1); text(c, f"{m} {'листок' if m == 1 else ('листки' if m < 5 else 'листків')}", PW / 2, 290, 34, '2f7d1f', True, 'c')
def s_regrow(c, t):                    # 34.35 – 36.9
    section(c, 420, dry=False); gx, gy = 250, 520; k = seg(t, 34.5, 36.6)
    roots(c, gx, gy + 10); c.move_to(gx, 420); c.line_to(gx, gy); c.set_source_rgba(*hx('9ccf4a')); c.set_line_width(8); c.stroke(); gpoint(c, gx, gy)
    splant(c, t, gx, 422, .45 + .75 * k, leaves=2 + int(3 * k), seed=7)
    day = 1 + int(6 * k); card(c, 330, 520, 170, 110); text(c, 'день', 415, 562, 24, '4a5a68', False, 'c'); text(c, str(day), 415, 612, 46, '2f7d1f', True, 'c')
    pchip(c, t, 35.8, 'відростають ✓', PW / 2, 60, 32, '2f7d1f')
def s_dry(c, t):                       # 36.9 – 44.65
    section(c, 420, dry=False)
    if t > 41.2:
        c.save(); c.push_group(); section(c, 420, dry=True); c.pop_group_to_source(); c.paint_with_alpha(seg(t, 41.2, 41.9)); c.restore()
    gx = 270; gy = 420 - 40 * seg(t, 39.0, 39.8); dk = seg(t, 42.6, 43.8)
    roots(c, gx, 424, col='c9b08a', L=170); splant(c, t, gx, 424, 1.1 + .15 * dk, dead=dk, leaves=5, seed=8, bend=.2 * dk); c.save(); popscale(c, t, 37.8, gx, gy, .5); gpoint(c, gx, gy); c.restore()
    pchip(c, t, 37.9, 'конус наростання', PW / 2, 60, 28)
    if t > 39.3:
        a = seg(t, 39.3, 39.8); c.set_source_rgba(1, 1, 1, a); c.set_line_width(3); c.set_dash([10, 8]); c.move_to(0, 420); c.line_to(PW, 420); c.stroke(); c.set_dash([])
        pchip(c, t, 39.3, 'вище ґрунту', 420, 300, 24, 'b0302a')
    pchip(c, t, 41.4, 'або в сухому шарі', 360, 520, 24, '5a3c22')
    if t > 42.7:
        a = seg(t, 42.7, 43.0); c.set_source_rgba(*hx('d63a2f', a)); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for p, q in [((gx - 28, gy - 28), (gx + 28, gy + 28)), ((gx + 28, gy - 28), (gx - 28, gy + 28))]: c.move_to(*p); c.line_to(*q); c.stroke()
    pchip(c, t, 43.1, 'сходи гинуть повністю', PW / 2, 130, 28, 'b0302a')
def s_slow(c, t):                      # 44.65 – 48.55
    k = seg(t, 44.8, 48.5); sky(c, '8fc6ea', 'eef6fb'); far_field(c); soil(c)
    c.set_source_rgba(1, 1, 1, .9); c.set_line_width(3); c.set_dash([14, 10]); c.move_to(270, 360); c.line_to(270, PH - 120); c.stroke(); c.set_dash([])
    splant(c, t, 140, GY + 190, .6 + .6 * k, leaves=4 + int(2 * k), seed=21); splant(c, t, 400, GY + 190, .5 + .2 * k, leaves=4, seed=22)
    pchip(c, t, 45.0, 'норма', 140, 350, 26, '2f7d1f'); pchip(c, t, 45.5, 'після заморозку', 400, 350, 24, 'b0302a')
    clock(c, PW / 2, 170, 80, (t - 44.65) / 3.9 * .9 % 1); pchip(c, t, 46.6, 'ріст сповільнюється', PW / 2, 270, 24)
def s_veg(c, t):                       # 48.55 – 52.5
    sky(c, '8fc6ea', 'eef6fb'); far_field(c); soil(c); rows(c, scale=1.1)
    card(c, 40, 120, 460, 360); text(c, 'період вегетації', PW / 2, 180, 32, '2b2b2b', True, 'c')
    w1 = 300 * seg(t, 48.8, 50.3); rr(c, 70, 240, max(w1, 1), 50, 25); c.set_source(lg(c, 70, 0, 370, 0, [(0, '9ccf4a'), (1, '3f8f2a')])); c.fill()
    text(c, 'норма', 70, 330, 24, '4a5a68', False)
    w2 = 90 * seg(t, 51.4, 52.3)
    if w2 > 1: rr(c, 70 + 300 - 20, 240, w2 + 20, 50, 25); c.set_source_rgba(*hx('d6533a')); c.fill(); rr(c, 70, 240, 300, 50, 25); c.set_source(lg(c, 70, 0, 370, 0, [(0, '9ccf4a'), (1, '3f8f2a')])); c.fill()
    if t > 51.6: c.save(); popscale(c, t, 51.6, 400, 400); text(c, '+2–3 тижні', 400, 410, 40, 'b0302a', True, 'c'); c.restore()
def s_yield(c, t):                     # 52.5 – 57.5
    sky(c, '8fc6ea', 'eef6fb'); far_field(c); soil(c); rows(c, scale=1.1)
    card(c, 40, 90, 460, 560); text(c, 'врожай', PW / 2, 150, 36, '2b2b2b', True, 'c')
    base = 560; H = 300 * seg(t, 52.7, 53.6)
    for i, (frac, col, lab) in enumerate([(1, '4fa83a', 'норма'), (1 - .15 * seg(t, 53.5, 54.4), 'e08a2a', 'після')]):
        x = 130 + i * 180; h = H * frac; rr(c, x, base - h, 100, max(h, 1), 10); c.set_source_rgba(*hx(col)); c.fill(); text(c, lab, x + 50, base + 40, 26, '4a5a68', False, 'c')
    if t > 53.6:
        a = seg(t, 53.6, 54.2); x = 310; c.set_source_rgba(*hx('d63a2f', .9 * a)); c.set_line_width(3); c.set_dash([8, 6]); rr(c, x, base - H, 100, H * .15, 8); c.stroke(); c.set_dash([])
    if t > 54.2: c.save(); popscale(c, t, 54.2, PW / 2, 220); text(c, '−10–20 %', PW / 2, 235, 56, 'b0302a', True, 'c'); c.restore()
    splant(c, t, 120, GY + 250, .8, seed=31); splant(c, t, 440, GY + 250, .55, seed=32, dead=.25)

SCENES = [(0, 2.95, s_intro), (2.95, 7.15, s_thermo), (7.15, 12.2, s_tips), (12.2, 15.95, s_white), (15.95, 19.85, s_recover),
          (19.85, 23.75, s_hardfrost), (23.75, 26.6, s_dies), (26.6, 32.35, s_under), (32.35, 34.35, s_five), (34.35, 36.9, s_regrow),
          (36.9, 44.65, s_dry), (44.65, 48.55, s_slow), (48.55, 52.5, s_veg), (52.5, 99, s_yield)]
XF = .3

# ---------------- captions ----------------
def load_groups():
    w = json.load(open(os.path.join(PROJ, "timeline", "words.json")))["words"]; fix = lambda s: s.replace('-1°C', '−1 °C').replace('-2-3°C', '−2…−3 °C').replace('2-3', '2–3').replace('10-20%', '10–20 %').replace('(', '').replace(')', '')
    groups, cur = [], []
    for x in w:
        if not any(ch.isalnum() for ch in x['word']):
            (cur or groups[-1])[-1]['w'] += ' ' + x['word']; continue
        cur.append(dict(w=fix(x['word']), s=x['start'], e=x['end']))
        if len(cur) == 3 or x['word'][-1] in ',.?!:)–': groups.append(cur); cur = []
    if cur: groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        end = groups[i + 1][0]['s'] if i + 1 < len(groups) and groups[i + 1][0]['s'] - g[-1]['e'] < .6 else g[-1]['e'] + .3
        out.append((g[0]['s'], end, g))
    return out
GROUPS = load_groups()
def captions(c, t):
    for s, e, g in GROUPS:
        if s <= t < e:
            fs = 32
            while True:
                A.font(c, fs); sp = c.text_extents(' ').x_advance + 4; ws = [c.text_extents(x['w']).x_advance for x in g]; W = sum(ws) + sp * (len(g) - 1)
                if W < PW - 90 or fs <= 20: break
                fs -= 1
            k = backout((t - s) / .25); y = 868; c.save(); c.translate(PW / 2, y); c.scale(.9 + .1 * k, .9 + .1 * k); c.translate(-PW / 2, -y)
            rr(c, PW / 2 - W / 2 - 24, y - 40, W + 48, 64, 30); c.set_source_rgba(*hx('16231a', .78)); c.fill()
            x = PW / 2 - W / 2
            for wd, ww in zip(g, ws):
                on = wd['s'] <= t; text(c, wd['w'], x, y + 4, fs, 'ffd23a' if on and t < wd['e'] + .15 else ('ffffff' if on else 'b8c4bc')); x += ww + sp
            c.restore(); return

def frame(t):
    S = cairo.ImageSurface(cairo.FORMAT_RGB24, PW * SC, PH * SC); c = cairo.Context(S); c.scale(SC, SC)
    i = max(j for j, (a, b, f) in enumerate(SCENES) if a <= t)
    c.save(); SCENES[i][2](c, t); c.restore()
    a0 = SCENES[i][0]
    if i > 0 and t < a0 + XF:
        c.save(); c.push_group(); SCENES[i - 1][2](c, t); c.pop_group_to_source(); c.paint_with_alpha(1 - ss((t - a0) / XF)); c.restore()
    captions(c, t)
    fade = min(1, t / .5, (DUR - t) / .8)
    if fade < 1: c.set_source_rgba(0, 0, 0, 1 - max(fade, 0)); c.paint()
    return S

def render_chunk(args):
    f0, f1, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{PW * SC}x{PH * SC}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(f0, f1): S = frame(n / FPS); S.flush(); p.stdin.write(bytes(S.get_data()))
    p.stdin.close(); p.wait(); return path

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--preview"); ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
    if a.preview:
        for ts in a.preview.split(","): frame(float(ts)).write_to_png(os.path.join(B, f"still_{float(ts):05.1f}.png"))
        sys.exit()
    N = int(DUR * FPS); k = math.ceil(N / (a.workers * 3)); jobs = [(i, min(N, i + k), os.path.join(B, f"chunk_{i:05d}.mp4")) for i in range(0, N, k)]
    with Pool(a.workers) as pool: parts = pool.map(render_chunk, jobs)
    lst = os.path.join(B, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out = os.path.join(PROJ, "out", "Заморозки_і_кукурудза_агро.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(PROJ, "build", "mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)
