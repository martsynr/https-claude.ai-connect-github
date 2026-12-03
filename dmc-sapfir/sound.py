"""Synthesised sound design for the DMC Sapfir animation.

  node events.mjs        # dumps animation timings -> events.json
  python3 sound.py       # -> out/sfx.wav (effects only)
Then render.mjs (or the ffmpeg line at the bottom) mixes sfx under the voiceover.
Every effect is generated with numpy and placed on an event from the animation timeline.
"""
import json, wave, numpy as np, os

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
E = json.load(open(os.path.join(HERE, 'events.json')))
DUR, VO = E['DUR'], E['VO']
v = lambda x: x + VO
rng = np.random.default_rng(7)
L = np.zeros(int(SR * (DUR + 1))); Rch = np.zeros_like(L)

def add(t, sig, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(L) or i + len(sig) <= 0: return
    if i < 0: sig, i = sig[-i:], 0
    sig = sig[:len(L) - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(.5 * (1 - pan)) * 1.41
    Rch[i:i + len(sig)] += sig * np.sqrt(.5 * (1 + pan)) * 1.41

def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a=.003, decay=None):
    t = tt(d); e = np.minimum(1, t / max(a, 1e-4))
    return e * (np.exp(-t / decay) if decay else 1)
def band(n, lo, hi, tilt=0.0):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    m = 1 / (1 + ((f - (lo + hi) / 2) / ((hi - lo) / 2 + 1e-9)) ** 4)
    if tilt: m *= (np.maximum(f, 20) / 1000) ** tilt
    y = np.fft.irfft(X * m, n); return y / (np.abs(y).max() + 1e-9)
def glide(d, f0, f1, shape='exp'):
    t = tt(d); f = f0 * (f1 / f0) ** (t / d) if shape == 'exp' else f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

# ---- building blocks ----
def pop(f=600, d=.11, bright=.25):
    """bubbly 'bloop': quick upward pitch blip + soft click"""
    s = glide(d, f * .75, f * 1.35) * env(d, .002, d / 4)
    s += bright * np.sin(2 * np.pi * f * 2.01 * tt(d)) * env(d, .001, d / 9)
    s[:60] += np.linspace(.3, 0, 60) * rng.standard_normal(60)
    return s
def ting(f=1046, d=1.6):
    t = tt(d); s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (d / (1 + k * .6)))
                   for k, a in [(1, 1), (2.76, .35), (5.4, .12)])
    return s * env(d, .002)
def thud(d=.35, f0=140, f1=48):
    return glide(d, f0, f1) * env(d, .002, .09) + .25 * band(int(d * SR), 80, 400) * env(d, .001, .03)
def whoosh(d=.55, lo=300, hi=4000, peak=.55):
    n = int(d * SR); t = tt(d); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    e *= np.interp(t / d, [0, peak, 1], [0, 1, 0]) ** .5
    a = band(n, lo, hi * .35, -.5); b = band(n, lo * 2, hi, .3)   # dark -> bright sweep
    w = np.clip(t / d / peak, 0, 1)
    return (a * (1 - w) + b * w) * e
def tick(f=2600, d=.03):
    return np.sin(2 * np.pi * f * tt(d)) * env(d, .0005, .006)
def grains(t0, t1, n, fl=2200, fh=5200, g=.18, curve=1.0, pan=.8):
    for i in range(n):
        u = (i / max(1, n - 1)) ** curve
        t = t0 + (t1 - t0) * u + rng.uniform(-.02, .02)
        add(t, tick(rng.uniform(fl, fh), .025), g * rng.uniform(.4, 1), rng.uniform(-pan, pan))
def bed(t0, t1, lo, hi, g, fade=.8, wobble=.0):
    d = t1 - t0; n = int(d * SR); t = tt(d)
    e = np.minimum(1, np.minimum(t / fade, (d - t) / fade)).clip(0)
    if wobble: e *= 1 + wobble * np.sin(2 * np.pi * .23 * t) * np.sin(2 * np.pi * .07 * t + 1)
    add(t0, band(n, lo, hi, -.3) * e, g, -.2); add(t0 + .013, band(n, lo, hi, -.3) * e, g, .2)

PENTA = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.7, 1318.5, 1568.0]

# ---- 1. dot landings ----
kf = E['kf']
ring = set(round(x, 2) for x in E['ring'])
letter_i = 0
for k in kf:
    if k['hop'] == 0: continue
    t, r = k['t'], max(k['r'], 6)
    if k['hop'] < 0:                       # first fall from the top
        add(t - .45, glide(.45, 1800, 500) * env(.45, .05) * np.linspace(.4, 1, int(.45 * SR)), .08)
        add(t, pop(392, .14), .5); continue
    if t < 2.3:                            # hopping over the letters: rising pentatonic
        add(t, pop(PENTA[letter_i % 9] * .5, .12), .45, (k['x'] - 540) / 700); letter_i += 1; continue
    if round(t, 2) in ring:                # the 9 points of the ring
        idx = sorted(ring).index(round(t, 2))
        add(t, pop(PENTA[idx] * .5, .12), .45, (k['x'] - 540) / 600); continue
    if abs(t - 2.4) < .01 or abs(t - 56.95) < .01:   # landing as the dot over the i
        add(t, pop(784, .12), .45); add(t, ting(1568, 1.4), .12); continue
    if abs(t - 22.35) < .01:               # seed hits the ground
        add(t, thud(.4, 120, 45), .7); add(t, band(int(.25 * SR), 300, 2500) * env(.25, .002, .05), .12); continue
    if abs(t - 60.3) < .01: continue       # handled by the logo chime
    f = 560 * (24 / r) ** .45              # smaller dot -> higher pitch
    add(t, pop(f, .12), .45, (k['x'] - 540) / 700)

# ---- 2. scene transitions ----
for s in E['scenes']:
    if s['exit'] < DUR - 1: add(s['exit'] - .05, whoosh(.6), .16)

# ---- 3. counter 1-2-4-8-16 ----
for i, t in enumerate(E['lv']):
    add(t, thud(.3, 90 + i * 25, 45), .45)
    add(t, tick(3200, .04), .25)
    grains(t, t + .45, 10 + i * 6, g=.08)
add(E['lv'][-1], ting(523.25, 1.8), .12); add(E['lv'][-1], ting(784, 1.6), .08)
add(v(10.5), whoosh(.35, 800, 6000, .3), .1)          # "т/га" slides in

# ---- 4. ring: rays + heat shimmer ----
bed(v(14.4), v(15.9), 1500, 7000, .025, .4, .6)

# ---- 5. halftone corn appears, then leaves dry ----
grains(v(15.35), v(16.5), 90, 1800, 4800, .1, .8)
for i in range(70):                                        # dry crackle
    add(v(16.6) + rng.uniform(0, 1.8), band(int(.02 * SR), 2000, 9000) * env(.02, .001, .004), .05, rng.uniform(-.6, .6))

# ---- 6. snow wind + sprout ----
bed(v(19.6), v(25.6), 200, 1400, .05, 1.0, .5)
add(v(20.5), glide(.9, 220, 660) * env(.9, .05, .5), .12)      # root/stem growing
add(v(20.65), glide(1.0, 330, 990) * env(1.0, .08, .5), .07)
add(v(21.0), whoosh(.5, 600, 5000, .4), .1, -.4)              # leaves unfold
add(v(21.25), whoosh(.45, 700, 5500, .4), .09, .4)
add(v(21.1), ting(1318.5, 1.2), .05)

# ---- 7. steppe / forest-steppe field ----
grains(v(27.8), v(28.7), 60, 1500, 3500, .08)
grains(v(28.7), v(29.6), 60, 2600, 5200, .08)
add(v(28.6), whoosh(.9, 300, 3000, .5), .06)

# ---- 8. no-till / strip-till ----
grains(v(34.6), v(35.3), 50, 900, 2200, .08)
for j in range(4):                                         # strips cut through the stubble
    t = v(35.5) + j * .13
    add(t, band(int(.18 * SR), 1200, 6000) * env(.18, .005, .06), .1, -.6 + j * .4)

# ---- 9. drop appears, evaporates ----
grains(v(36.2), v(37.2), 70, 2500, 6000, .08, 1.3)
bed(v(38.9), v(45.0), 3000, 12000, .03, 1.5, .4)
for i in range(30):                                        # rising droplets
    t = v(38.9) + rng.uniform(0, 5.5); f = rng.uniform(900, 1600)
    add(t, glide(.09, f, f * 1.8) * env(.09, .002, .03), .04, rng.uniform(-.5, .5))

# ---- 10. plasticity: soils, weather, spectrum slide ----
grains(v(48.68), v(49.4), 40, 1500, 4000, .08)
for j, t in enumerate([v(49.36), v(49.5), v(49.65)]):
    add(t, pop(PENTA[2 + j * 2] * .5, .12), .3, -.5 + j * .5)
slide = glide(2.4, 330, 880) * env(2.4, .3) * np.interp(tt(2.4), [0, 2.1, 2.4], [1, 1, 0])
add(v(50.8), slide * (1 + .3 * np.sin(2 * np.pi * 7 * tt(2.4))), .05)

# ---- 11. logo assembles from dots, chime when the dot merges ----
swell = band(int(1.5 * SR), 400, 9000, .3) * (tt(1.5) / 1.5) ** 2.2
add(58.85, swell, .12)
grains(58.95, 60.4, 220, 1800, 6500, .07, .7)
for f, g in [(523.25, .2), (659.25, .14), (783.99, .14), (1046.5, .1), (1568, .05)]:
    add(60.3, ting(f, 3.2), g)
add(60.3, thud(.6, 80, 40), .35)

# ---- write ----
st = np.stack([L, Rch], 1); st /= np.abs(st).max() / .5   # peak -6 dBFS
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
with wave.open(os.path.join(HERE, 'out', 'sfx.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('out/sfx.wav', st.shape[0] / SR, 's')
