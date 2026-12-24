"""Звук для різдвяного ролика Mais: м'який пад, челеста, дзвіночки,
шум вітру над полем, свисти на прольотах. Усе синтезовано.

Запуск: python3 sound.py  ->  sound.wav, mais-christmas-sound.mp4
"""
import os, subprocess
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
SR, DUR = 48000, 26.1
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(3)
L = np.zeros(N); R = np.zeros(N)

def hz(note):  # MIDI -> Гц
    return 440 * 2 ** ((note - 69) / 12)

def add(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[:N - i] * gain
    L[i:i+len(sig)] += sig * np.sqrt((1 - pan) / 2)
    R[i:i+len(sig)] += sig * np.sqrt((1 + pan) / 2)

def env_ad(n, a, d):
    tt = np.arange(n) / SR
    return np.minimum(tt / a, 1) * np.exp(-tt / d)

def bell(note, dur=3.5, bright=1.0):
    """челеста / дзвіночок: сума негармонічних обертонів з різним згасанням"""
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(note)
    s = np.zeros(n)
    for ratio, amp, dec in [(1, 1, 1.6), (2, .45, .9), (3.01, .22*bright, .5), (4.2, .12*bright, .3), (5.43, .07*bright, .18)]:
        s += amp * np.sin(2*np.pi*f*ratio*tt + rng.uniform(0, 6)) * np.exp(-tt / (dec * dur / 3.5))
    return s * np.minimum(tt / .004, 1) * .25

def pad(notes, dur, att=1.2, rel=1.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = np.zeros(n)
    for nt in notes:
        for det in (-0.07, 0, 0.07):
            f = hz(nt + det)
            s += np.sin(2*np.pi*f*tt) + 0.25*np.sin(4*np.pi*f*tt) + 0.08*np.sin(6*np.pi*f*tt)
    e = np.minimum(tt / att, 1) * np.clip((dur - tt) / rel, 0, 1)
    sos = butter(2, 1800, "low", fs=SR, output="sos")
    return sosfilt(sos, s * e) / (len(notes) * 3) * .5

def noise_band(dur, f_lo, f_hi):
    n = int(dur * SR)
    sos = butter(2, [f_lo, f_hi], "band", fs=SR, output="sos")
    return sosfilt(sos, rng.normal(0, 1, n))

def sweep_noise(dur, f0, f1, shape):
    """шумовий свист, що змінює висоту (whoosh / riser)"""
    n = int(dur * SR); out = np.zeros(n); blk = 1024
    fs = np.geomspace(f0, f1, n // blk + 1)
    noise = rng.normal(0, 1, n)
    zi = np.zeros((2, 2))
    for k in range(0, n, blk):
        fc = fs[k // blk]
        sos = butter(2, [fc*0.7, min(fc*1.4, SR/2-100)], "band", fs=SR, output="sos")
        out[k:k+blk], zi = sosfilt(sos, noise[k:k+blk], zi=zi)
    tt = np.linspace(0, 1, n)
    return out * shape(tt)

# ---------------- музика: пад і челеста -----------------------------------
# D – Bm – G – A … ре мажор, тихо й тепло
D, Bm, G, A, Em = [50, 57, 62, 66], [47, 54, 62, 66], [43, 55, 62, 67], [45, 57, 61, 64], [52, 55, 59, 64]
prog = [(0.0, D, 4.6), (4.2, Bm, 3.4), (7.2, G, 3.0), (9.8, A, 2.8),
        (12.2, D, 3.0), (14.8, Bm, 2.8), (17.2, G, 2.8), (19.6, Em, 2.6), (21.9, D, 4.2)]
for at, ch, du in prog:
    add(pad(ch, du + 1.2, att=1.0 if at else 2.0), at, gain=0.9)

# челеста: тихі арпеджіо, мелодія під рух камери
mel = [(1.25, 81, .2), (2.0, 86, -.3), (2.6, 85, .3), (3.3, 81, -.2),
       (4.4, 83, .2), (5.0, 86, -.2), (6.85, 88, .25), (7.45, 86, -.25), (8.05, 90, 0),
       (12.4, 78, -.3), (13.0, 81, .3), (13.6, 85, -.2), (14.2, 86, .2),
       (15.0, 83, -.3), (15.6, 86, .3), (16.2, 90, -.2), (17.4, 79, .3), (18.0, 83, -.3),
       (18.6, 86, .2), (19.8, 79, -.2), (20.4, 83, .2), (21.0, 88, 0),
       (22.6, 86, -.3), (23.0, 90, .3), (23.5, 93, 0), (24.2, 90, -.2)]
for at, nt, pn in mel:
    add(bell(nt, 3.0), at, pan=pn, gain=0.75)

# ---------------- ефекти ---------------------------------------------------
# 1.2 с — спалах зірки: дзвін + мерехтіння
add(bell(93, 4.0, 1.6), 1.2, gain=0.9)
for k in range(26):  # мерехтливі іскорки, поки зірка наближається
    at = 1.3 + k * 0.15 + rng.uniform(0, .08)
    add(bell(int(rng.choice([93, 95, 98, 100, 102])), 1.0, 2.0), at, pan=rng.uniform(-.7, .7), gain=0.16)
# 2.2–5.3 — наближення: м'який райзер
add(sweep_noise(3.2, 300, 4000, lambda x: x**2.2 * np.minimum((1 - x) * 12, 1)), 2.2, gain=0.22)
# 5.4 — перетворення на сніжинку: акорд дзвонів + каскад іскор
for nt, pn in [(74, -.3), (78, .3), (81, -.1), (86, .1), (90, 0)]:
    add(bell(nt, 5.0, 1.3), 5.35, pan=pn, gain=0.6)
for k in range(18):
    add(bell(int(102 - k), 0.8, 2), 5.4 + k * 0.045, pan=np.sin(k), gain=0.12)
boom = np.sin(2*np.pi*55*t[:int(2.5*SR)]) * env_ad(int(2.5*SR), .02, .7)
add(boom, 5.35, gain=0.35)
# 6.8 / 7.4 — логотип і текст: м'які «дзиньки»
add(bell(86, 2.5, .6), 6.8, gain=0.45); add(bell(90, 2.5, .6), 7.4, gain=0.4)
# 8.0 — смужка: тихий свист зліва направо
sw = sweep_noise(0.9, 2000, 7000, lambda x: np.sin(np.pi * x))
n = len(sw); pan = np.linspace(-1, 1, n)
i = int(8.0 * SR); L[i:i+n] += sw*np.sqrt((1-pan)/2)*.12; R[i:i+n] += sw*np.sqrt((1+pan)/2)*.12

# 9.5–12.3 — проліт крізь сніжинку: наростальний свист і повітряний «вух»
add(sweep_noise(2.6, 150, 2500, lambda x: x**1.8 * np.minimum((1 - x) * 6, 1)), 9.5, gain=0.4)
add(sweep_noise(1.6, 2500, 200, lambda x: np.exp(-x * 3) * np.minimum(x * 30, 1)), 12.0, gain=0.35)
add(bell(98, 2.0, 2), 11.9, pan=.4, gain=0.25)

# 11.5–21.8 — над полем: вітер і шелест листя
wind = noise_band(10.8, 120, 900)
mod = 0.6 + 0.4 * np.sin(2*np.pi*0.23*np.arange(len(wind))/SR) * np.sin(2*np.pi*0.11*np.arange(len(wind))/SR + 1)
x = np.linspace(0, 1, len(wind))
add(wind * mod * np.minimum(x*5, 1) * np.minimum((1-x)*4, 1), 11.4, pan=-.2, gain=0.09)
rustle = noise_band(10.8, 2500, 8000)
gate = np.repeat(np.clip(rng.normal(0.25, 0.25, len(rustle)//2400 + 1), 0, 1), 2400)[:len(rustle)]
gate = np.convolve(gate, np.ones(2400)/2400, "same")
add(rustle * gate * np.minimum(x*4, 1) * np.minimum((1-x)*3, 1), 11.4, pan=.3, gain=0.05)
# 18.0–21.9 — підліт до волоті: повільний світлий райзер
add(sweep_noise(3.8, 500, 6000, lambda x: x**2.5 * np.minimum((1 - x) * 10, 1)), 18.1, gain=0.12)
for k in range(10):
    add(bell(int(rng.choice([95, 98, 100])), 1.2, 2), 19.0 + k*0.27, pan=rng.uniform(-.5, .5), gain=0.1)

# 22.05 — спалах: акорд, сніжинка обертається
for nt, pn in [(62, 0), (74, -.3), (78, .3), (81, -.1), (86, .2), (93, 0)]:
    add(bell(nt, 5.5, 1.2), 22.0, pan=pn, gain=0.55)
add(boom, 22.0, gain=0.3)
# іскорки під обертання сніжинки (3 с)
for k in range(16):
    add(bell(int(rng.choice([98, 100, 102, 105])), 0.9, 2), 22.2 + k*0.19, pan=np.sin(k*.8)*.6, gain=0.09)
add(bell(86, 2.5, .6), 22.6, gain=0.4); add(bell(90, 2.5, .6), 23.0, gain=0.38)
sw = sweep_noise(0.9, 2000, 7000, lambda x: np.sin(np.pi*x)); n = len(sw); pan = np.linspace(-1, 1, n)
i = int(23.5*SR); L[i:i+n] += sw*np.sqrt((1-pan)/2)*.12; R[i:i+n] += sw*np.sqrt((1+pan)/2)*.12

# ---------------- реверб і мастер ------------------------------------------
ir_n = int(2.8 * SR); tt = np.arange(ir_n) / SR
irL = rng.normal(0, 1, ir_n) * np.exp(-tt / 0.75); irR = rng.normal(0, 1, ir_n) * np.exp(-tt / 0.75)
irL[:int(.02*SR)] = 0; irR[:int(.02*SR)] = 0
wetL = fftconvolve(L, irL)[:N]; wetR = fftconvolve(R, irR)[:N]
wet_gain = 0.6 * np.sqrt(np.mean(L**2) / (np.mean(wetL**2) + 1e-12))
outL, outR = L + wetL*wet_gain, R + wetR*wet_gain
fade = np.minimum(t / 0.3, 1) * np.clip((DUR - t) / 2.0, 0, 1)
out = np.stack([outL*fade, outR*fade], 1)
out = out / np.abs(out).max() * 0.8
wavfile.write(os.path.join(HERE, "sound.wav"), SR, out.astype(np.float32))

video = os.path.join(HERE, "mais-christmas.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", os.path.join(HERE, "sound.wav"),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-shortest", "-movflags", "+faststart",
                os.path.join(HERE, "mais-christmas-sound.mp4")], check=True)
print("done")
