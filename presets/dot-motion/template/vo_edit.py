"""Remove the spoken "Слайд N" slide labels from the voiceover.
python3 vo_edit.py  -> voiceover.wav (edited) + vo-words.json (Whisper word timings remapped to the edited audio)
CUTS are [start, end) in the original file, found with Whisper + ffmpeg silencedetect."""
import json, re, subprocess, wave, numpy as np
SR = 48000
CUTS = [(0.0, 2.15),      # "Слайд 1. Титульний."
        (8.37, 9.58), (37.44, 38.58), (91.52, 92.90), (112.32, 113.46), (145.92, 147.09), (171.92, 173.02),
        (206.64, 207.88), (216.97, 218.20), (226.16, 227.37), (253.95, 255.44), (264.32, 265.69),
        (272.72, 274.15), (302.32, 303.88)]
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voiceover-original.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                                 capture_output=True).stdout, np.int16).astype(np.float32) / 32768
keep, prev = [], 0.0
for s, e in CUTS:
    if s > prev: keep.append((prev, s))
    prev = e
keep.append((prev, len(a) / SR))
fade = int(.008 * SR); parts = []
for s, e in keep:
    seg = a[int(s * SR):int(e * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade); parts.append(seg)
out = np.concatenate(parts)
with wave.open('voiceover.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
def remap(t):
    shift = 0
    for s, e in CUTS:
        if t >= e: shift += e - s
        elif t >= s: return None
    return round(t - shift, 2)
words = []
for line in open('vo-words-original.txt', encoding='utf-8'):
    if not line.startswith('   '): continue
    for tok in line.split():
        w, t = tok.rsplit('@', 1); nt = remap(float(t))
        if nt is not None and not re.match(r'^(Слайд|Титульний\.?|\d+\.)$', w): words.append([w, nt])
json.dump(words, open('vo-words.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('edited', round(len(out) / SR, 2), 's;', len(words), 'words')
