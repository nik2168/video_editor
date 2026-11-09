#!/bin/zsh
# Analyse a reference video before recreating its style.
#   analyze-ref.sh <reference.mp4> <out_dir>
# Writes to <out_dir>:
#   info.txt            ffprobe + loudness
#   f1/ sheet1-*.png    1 fps contact sheets (5x4, 360 px tiles)
#   f2/ s2_*.png        2 fps contact sheets (6x5, 240 px tiles), for motion detail
#   audio.wav           48 kHz mono
#   transcript.json     word timings (is there a narrator? what does it say?)
#   sep/audio.wav       voice only (DeepFilterNet)
#   resid.wav           music + SFX (mix minus voice), which feeds match-music.py
#   profile.txt         voice pitch, voice vs bed balance, bed band balance, beat strength, SFX density
# Needs: ffmpeg, npx hyperframes, the workspace's tools/deep-filter and tools/.venv-enhance (numpy/scipy).
set -e
REF=${1:?reference video}
OUT=${2:?out dir}
WS=${WS:-/Users/nikhilkoshal/Documents/video_editor}
PY=${PY:-$WS/tools/.venv-enhance/bin/python}
HF=${HF:-hyperframes@0.8.92}
HERE=${0:A:h}
mkdir -p $OUT/f1 $OUT/f2
{
  ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels -of default=nw=1 "$REF"
  ffmpeg -i "$REF" -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "I:|LRA:" | head -2
} > $OUT/info.txt
ffmpeg -v error -y -i "$REF" -vf "fps=1,scale=360:-1" $OUT/f1/%03d.png
ffmpeg -v error -y -i $OUT/f1/%03d.png -vf "tile=5x4:padding=4:color=red" $OUT/sheet1-%d.png
ffmpeg -v error -y -i "$REF" -vf "fps=2,scale=240:-1" $OUT/f2/%03d.png
ffmpeg -v error -y -i $OUT/f2/%03d.png -vf "tile=6x5:padding=3:color=red" $OUT/s2_%d.png
ffmpeg -v error -y -i "$REF" -vn -ac 1 -ar 48000 $OUT/audio.wav
(cd $OUT && npx --yes $HF transcribe audio.wav -d . --json >/dev/null 2>&1 || true)
rm -rf $OUT/sep && $WS/tools/deep-filter -D -o $OUT/sep $OUT/audio.wav >/dev/null 2>&1
$PY $HERE/ref_profile.py $OUT/audio.wav $OUT/sep/audio.wav $OUT/resid.wav | tee $OUT/profile.txt
cat $OUT/info.txt
echo "sheets: $OUT/sheet1-*.png (1 fps) and $OUT/s2_*.png (2 fps); transcript: $OUT/transcript.json"
