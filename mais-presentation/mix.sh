#!/bin/bash
# Put the synthesized soundtrack (out/sfx.wav) onto the rendered video, normalised to -16 LUFS.
set -e; cd "$(dirname "$0")"
VID=${1:-out/mais-presentation.mp4}
ffmpeg -y -v error -i "$VID" -i out/sfx.wav -filter_complex "[1:a]acompressor=threshold=0.08:ratio=3:attack=5:release=250:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest out/tmp-mix.mp4
mv out/tmp-mix.mp4 "$VID"
