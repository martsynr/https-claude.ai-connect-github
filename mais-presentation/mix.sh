#!/bin/bash
# Mix the voiceover (voiceover.wav, "Слайд N" phrases removed by vo_edit.py) with the synthesized SFX
# (out/sfx.wav, ducked under the voice) and mux onto the rendered video. Normalised to -14 LUFS.
set -e; cd "$(dirname "$0")"
VID=${1:-out/mais-presentation.mp4}
VO=$(node -e "console.log(require('./events.json').VO)")         # voice offset, s (VO in index.html)
DUR=$(node -e "console.log(require('./events.json').DUR)")
DELAY=$(node -e "console.log(Math.round($VO*1000))")
FADE=$(node -e "console.log(($DUR-1.6).toFixed(2))")
ffmpeg -y -v error -i "$VID" -i voiceover.wav -i out/sfx.wav -filter_complex "\
[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=${DELAY}:all=1,apad,asplit=2[vo][key];\
[2:a]volume=0.5[s];[s][key]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=400[sfx];\
[vo][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,afade=t=out:st=${FADE}:d=1.6[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest out/tmp-mix.mp4
mv out/tmp-mix.mp4 "$VID"
