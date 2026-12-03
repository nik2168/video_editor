#!/bin/sh
# One render, two formats (user 11-14): the 16:9 picture (bridge + story, no captions) at 1080p 60 fps, caption overlays
# per format (transparent ProRes), then
#   16:9 long  = the WHOLE cat Short (16:9) + this picture + 16:9 captions + the 16:9 mix
#   9:16 Short = the centre 9:16 strip of this picture from the end of the bridge (7 s), scaled to 1080x1920 + 9:16 captions + the Short mix
# usage: sh build/final.sh [--skip-render]
set -e
cd "$(dirname "$0")/.."
O=/Users/nikhilkoshal/Documents/video_editor/output; C=$O/car-lightning; HF="npx --yes hyperframes@0.8.212 render --fps 60 -w 1"
if [ "$1" != "--skip-render" ]; then
  (cd landscape && $HF --browser-gpu -o $C/car-lightning-16x9-picture.mp4 > ../renders/render-16x9.log 2>&1)
  (cd caps169 && $HF --format mov -o $C/_caps169.mov > ../renders/render-caps169.log 2>&1)
  (cd caps916 && $HF --format mov -o $C/_caps916.mov > ../renders/render-caps916.log 2>&1)
fi
# 16:9 story part with captions + mix, then the cat Short in front
ffmpeg -v error -y -i $C/car-lightning-16x9-picture.mp4 -i $C/_caps169.mov -i $C/car-lightning-mix-16x9.wav \
  -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -shortest $C/_story-16x9.mp4
ffmpeg -v error -y -i $O/cat-righting-16x9/cat-righting-16x9.mp4 -i $C/_story-16x9.mp4 -filter_complex \
  "[0:v]fps=60,format=yuv420p,setsar=1[v0];[1:v]fps=60,format=yuv420p,setsar=1[v1];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $C/car-lightning-16x9.mp4
# 9:16 Short: crop the centre strip (608x1080) from 7 s, scale to 1080x1920, captions, mix
ffmpeg -v error -y -ss 7 -i $C/car-lightning-16x9-picture.mp4 -i $C/_caps916.mov -i $C/car-lightning-mix.wav -filter_complex \
  "[0:v]crop=608:1080:656:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0.0,setsar=1[p];[p][1:v]overlay=0:0:format=auto,format=yuv420p[v]" \
  -map "[v]" -map 2:a -t 39 -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -movflags +faststart $C/car-lightning.mp4
for f in car-lightning-16x9.mp4 car-lightning.mp4; do echo "$f $(ffprobe -v error -show_entries stream=width,height,r_frame_rate -show_entries format=duration -of csv=p=0 $C/$f | tr '\n' ' ')"; done
