"""Builds assets/music.m4a for mais-hybrid: generated score + SFX on the scene cues.

  python motion/mais-hybrid/audio.py

Uses the studio kit (.claude/skills/make-2d-video/kit/audio). Cue times mirror
index.html: 88 bpm, one bar = 4 beats, scene changes on bars 2, 4, 6, 8, 10.5, 12.
"""
import os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, '..', '..', '.claude', 'skills', 'make-2d-video', 'kit', 'audio')
sys.path.insert(0, KIT)
from dsp import SR, secs, place, write_wav, db, rms_db  # noqa: E402
from music import render_score  # noqa: E402
from sfx import make  # noqa: E402

BAR = 60 / 88 * 4
B = lambda n: n * BAR
DUR = B(13) + .3

score = render_score([{"start": 0, "end": DUR, "mood": "hopeful", "intensity": .55}], DUR, seed=1)
out = np.zeros((secs(DUR + .5), 2), np.float32)
place(out, score[:len(out)], 0, db(-3))

def cue(name, at, gain_db, **kw):
    place(out, make(name, **kw), secs(at), db(gain_db))

# scene transitions
for n in (2, 4, 6, 8, 10.5):
    cue('whoosh', B(n) - .3, -16, seed=int(n * 10))
# 1: grain pouring into the bunker
cue('rain', 1.1, -24, dur=3.8, heavy=.3)
# 2: year counter, then the 100+ hit
cue('counter', B(2) + .4, -20, dur=2.2)
cue('hit', B(2) + 2.6, -14)
# 3: bars pop, the new one lands
for i in range(5):
    cue('pop', B(4) + .4 + i * .08, -24, pitch=.9 + i * .05)
cue('pop', B(4) + 1.0, -16, pitch=1.4)
# 4: the yield bar rises
cue('riser', B(6) + .2, -22, dur=1.6)
# 5: plots appear, parameters, the chosen one
cue('shimmer', B(8) + .3, -24, dur=1.8)
for i in range(5):
    cue('blip', B(8) + 2.9 + i * .18, -22, pitch=1 + i * .08)
cue('ding', B(8) + 5.0, -14)
# 6/7: route and the logo
cue('swish', B(10.5) + .2, -20)
cue('whoosh', B(12) - .2, -14, seed=7)
cue('shimmer', B(12) + .35, -18)

out *= db(-16 - rms_db(out))
peak = np.abs(out).max()
if peak > .95: out *= .95 / peak
with tempfile.TemporaryDirectory() as d:
    wav = os.path.join(d, 'mix.wav'); write_wav(wav, out)
    dst = os.path.join(HERE, 'assets', 'music.m4a'); os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '192k', dst], check=True)
print('wrote', dst)
