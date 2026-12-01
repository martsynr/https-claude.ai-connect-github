"""Builds assets/music.m4a for mais-hybrid: voiceover + generated score (ducked) + light SFX.

  python motion/mais-hybrid/audio.py

Uses the studio kit (.claude/skills/make-2d-video/kit/audio). Cue times mirror the
scene starts in index.html (word timestamps of assets/voiceover.mp3).
"""
import os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, '..', '..', '.claude', 'skills', 'make-2d-video', 'kit', 'audio')
sys.path.insert(0, KIT)
from dsp import SR, secs, place, write_wav, db, rms_db  # noqa: E402
from music import render_score  # noqa: E402
from sfx import make  # noqa: E402

DUR = 91.0
S = dict(hook=0, reg=3.2, years=10.4, fast=22.7, tip=25.8, narrow=35.5, demo=47.3, tricks=68.4, eco=79.0, next=84.1, end=86.6)

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

n = secs(DUR)
vo = np.zeros((n, 2), np.float32); v = load(os.path.join(HERE, 'assets', 'voiceover.mp3'))[:n]; vo[:len(v)] = v
vo *= db(-18 - rms_db(vo))

music = render_score([{"start": 0, "end": DUR, "mood": "hopeful", "intensity": .45}], DUR, seed=3)[:n]
music *= db(-18 - rms_db(music))
# duck the music under the voice: smoothed voice envelope -> gain between -13 dB (voice) and -5 dB (gaps / end card)
env = np.abs(vo).max(1)
win = secs(.25); env = np.convolve(env, np.ones(win) / win, 'same')
k = secs(.4); env = np.convolve(env, np.ones(k) / k, 'same')
speaking = np.clip(env / (env.max() * .08), 0, 1)
gain = db(-5) * (1 - speaking) + db(-13) * speaking
out = np.zeros((n, 2), np.float32)
place(out, music * gain[:len(music), None], 0)
place(out, vo, 0)

def cue(name, at, gain_db, **kw):
    place(out, make(name, **kw), secs(at), db(gain_db))

for key in ('reg', 'years', 'fast', 'tip', 'narrow', 'demo', 'tricks', 'eco', 'next'):
    cue('swish', S[key] - .15, -30, seed=int(S[key] * 10))
cue('counter', 13.5, -32, dur=3.9)
cue('pop', 17.4, -26, pitch=1.2)
cue('pop', 29.82, -28, pitch=1.4)
cue('blip', 42.1, -28)
cue('rain', 57.44, -34, dur=2.9, heavy=.2)
for t in (68.54, 72.9, 76.12):
    cue('pop', t, -28, pitch=1.1)
cue('whoosh', S['end'] - .2, -22, seed=7)
cue('shimmer', S['end'] + .35, -24)

peak = np.abs(out).max()
if peak > .95: out *= .95 / peak
with tempfile.TemporaryDirectory() as d:
    wav = os.path.join(d, 'mix.wav'); write_wav(wav, out)
    dst = os.path.join(HERE, 'assets', 'music.m4a')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', dst], check=True)
print('wrote', dst)
