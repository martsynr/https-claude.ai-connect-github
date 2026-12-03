#!/bin/bash
# Mix voiceover + synthesized SFX (ducked under the voice) and mux onto the rendered video.
# usage: ./mix.sh [video.mp4]   (video from render.mjs; audio track is replaced)
set -e
cd "$(dirname "$0")"
VID=${1:-out/dmc-sapfir.mp4}
DELAY=2200   # VO offset in ms (VO in index.html)
ffmpeg -y -v error -i "$VID" -i voiceover.mp3 -i out/sfx.wav -filter_complex "\
[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=${DELAY}:all=1,apad,asplit=2[vo][key];\
[2:a]volume=0.45[s];[s][key]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=400[sfx];\
[vo][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,afade=t=out:st=63.6:d=1.4[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest out/tmp-mix.mp4
mv out/tmp-mix.mp4 "$VID"
