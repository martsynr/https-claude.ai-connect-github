"""Synthesised sound design for the Mais presentation (no voiceover).
  node events.mjs && python3 sound.py   -> out/sfx.wav ; then ./mix.sh muxes it onto the video.
Effects follow the animation: dot landings, scene transitions, counters, dot images assembling;
plus a quiet ambient pad whose chord changes with each scene."""
import json, wave, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
E = json.load(open(os.path.join(HERE, 'events.json')))
DUR = E['DUR']; rng = np.random.default_rng(11)
L = np.zeros(int(SR * (DUR + 2))); Rr = np.zeros_like(L)

def add(t, sig, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(L): return
    if i < 0: sig, i = sig[-i:], 0
    sig = sig[:len(L) - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(1 - pan); Rr[i:i + len(sig)] += sig * np.sqrt(1 + pan)
tt = lambda d: np.arange(int(d * SR)) / SR
def env(d, a=.003, decay=None):
    t = tt(d); e = np.minimum(1, t / max(a, 1e-4)); return e * (np.exp(-t / decay) if decay else 1)
def band(n, lo, hi, tilt=0.0):
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    m = 1 / (1 + ((f - (lo + hi) / 2) / ((hi - lo) / 2 + 1e-9)) ** 4)
    if tilt: m *= (np.maximum(f, 20) / 1000) ** tilt
    y = np.fft.irfft(X * m, n); return y / (np.abs(y).max() + 1e-9)
def glide(d, f0, f1):
    t = tt(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR)
def pop(f=600, d=.11):
    s = glide(d, f * .75, f * 1.35) * env(d, .002, d / 4) + .25 * np.sin(2 * np.pi * f * 2.01 * tt(d)) * env(d, .001, d / 9)
    s[:60] += np.linspace(.3, 0, 60) * rng.standard_normal(60); return s
def ting(f, d=1.6):
    t = tt(d); return env(d, .002) * sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (d / (1 + k * .6))) for k, a in [(1, 1), (2.76, .35), (5.4, .12)])
def thud(d=.35, f0=140, f1=48): return glide(d, f0, f1) * env(d, .002, .09) + .25 * band(int(d * SR), 80, 400) * env(d, .001, .03)
def whoosh(d=.6):
    n = int(d * SR); t = tt(d); w = np.clip(t / d / .55, 0, 1)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return (band(n, 300, 1400, -.5) * (1 - w) + band(n, 600, 4500, .3) * w) * e
def tick(f=2600, d=.03): return np.sin(2 * np.pi * f * tt(d)) * env(d, .0005, .006)
def grains(t0, d, n, lo=2000, hi=5200, g=.08):
    for i in range(n):
        add(t0 + d * (i / max(1, n - 1)) ** .8 + rng.uniform(-.02, .02), tick(rng.uniform(lo, hi), .025), g * rng.uniform(.4, 1), rng.uniform(-.8, .8))

PENTA = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.7, 1318.5, 1568.0]
# dot landings: quick successive hops climb the pentatonic scale
step, last = 0, -9
for k in E['kf']:
    if k['hop'] == 0: continue
    t, r = k['t'], max(k['r'], 6)
    if k['hop'] < 0: add(t - .5, glide(.5, 1800, 500) * env(.5, .05) * np.linspace(.4, 1, int(.5 * SR)), .07); add(t, pop(392, .14), .5); continue
    step = step + 1 if t - last < .45 else 0; last = t
    f = PENTA[step % 9] * .5 if step else 560 * (24 / r) ** .45
    add(t, pop(f, .12), .45, max(-.8, min(.8, (k['x'] - 960) / 1100)))
# scene transitions
for s in E['scenes']:
    if not s['noExit']: add(s['b'] - .55, whoosh(), .14)
# cues placed by the animation
for c in E['sfx']:
    t = c['t']; k = c['k']
    if k == 'grains': grains(t, c.get('d', 1), c.get('n', 60), c.get('lo', 2000), c.get('hi', 5200))
    elif k == 'swell': d = c.get('d', 1.5); add(t, band(int(d * SR), 400, 9000, .3) * (tt(d) / d) ** 2.2, .12)
    elif k == 'chord':
        for f, g in [(523.25, .2), (659.25, .14), (783.99, .14), (1046.5, .1), (1568, .05)]: add(t, ting(f, 3.0), g)
        add(t, thud(.6, 80, 40), .3)
    elif k == 'whoosh': add(t, whoosh(.5), c.get('g', .12))
    elif k == 'count':                      # accelerating ticks, then a soft hit
        d = c.get('d', 1.2); n = 22
        for i in range(n): add(t + d * (1 - (1 - i / n) ** 1.6), tick(2400 + 60 * i, .025), .1, rng.uniform(-.3, .3))
        add(t + d, thud(.3, 110, 50), .35); add(t + d, tick(3400, .04), .2)
# ambient pad: soft chord per scene (C - Am - F - G cycle), slow fades
CH = [[130.81, 196.0, 261.63, 329.63], [110.0, 164.81, 220.0, 261.63], [87.31, 174.61, 220.0, 261.63], [98.0, 146.83, 196.0, 246.94]]
for i, s in enumerate(E['scenes']):
    a, b = s['a'], min(s['b'] if not s['noExit'] else DUR, DUR) + .8
    d = b - a; t = tt(d); e = np.minimum(1, np.minimum(t / 1.2, (d - t) / 1.2)).clip(0)
    sig = sum(np.sin(2 * np.pi * f * t + j) + np.sin(2 * np.pi * f * 1.004 * t) for j, f in enumerate(CH[i % 4])) / 8
    sig *= e * (1 + .15 * np.sin(2 * np.pi * .2 * t))
    add(a, sig, .05, -.25); add(a + .02, sig, .05, .25)
st = np.stack([L, Rr], 1)[:int(SR * DUR)]
fade = int(SR * 1.5); st[-fade:] *= np.linspace(1, 0, fade)[:, None]
st /= np.abs(st).max() / .7
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
with wave.open(os.path.join(HERE, 'out', 'sfx.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
print('out/sfx.wav', round(len(st) / SR, 2), 's')
