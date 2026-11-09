#!/bin/zsh
# Verify a render against the reference.
#   check-render.sh <render.mp4> <reference.mp4> <out_dir> <ref_t:our_t> [<ref_t:our_t> ...]
# Writes to <out_dir>:
#   pairs.png     reference | ours for each mapped beat (3 per row)
#   sheet*.png    2 fps contact sheets of the render (8x5, 220 px)
#   profile.txt   voice vs bed balance, bed bands, beat strength, SFX density of the render (compare with the reference's)
set -e
OURS=${1:?render}; REF=${2:?reference}; OUT=${3:?out dir}; shift 3
WS=${WS:-/Users/nikhilkoshal/Documents/video_editor}
PY=${PY:-$WS/tools/.venv-enhance/bin/python}
HERE=${0:A:h}
rm -rf $OUT && mkdir -p $OUT/p $OUT/f
i=0
for p in "$@"; do
  i=$((i+1)); r=${p%%:*}; o=${p##*:}; n=$(printf %02d $i)
  ffmpeg -v error -y -ss $r -i "$REF" -frames:v 1 -vf "scale=300:300:force_original_aspect_ratio=decrease,pad=300:300:(ow-iw)/2:(oh-ih)/2" $OUT/p/r$n.png
  ffmpeg -v error -y -ss $o -i "$OURS" -frames:v 1 -vf "scale=300:300:force_original_aspect_ratio=decrease,pad=300:300:(ow-iw)/2:(oh-ih)/2" $OUT/p/o$n.png
  ffmpeg -v error -y -i $OUT/p/r$n.png -i $OUT/p/o$n.png -filter_complex "hstack=2,pad=iw+6:ih+6:3:3:color=red" $OUT/p/p$n.png
done
[ $i -gt 0 ] && ffmpeg -v error -y -pattern_type glob -i "$OUT/p/p*.png" -vf "tile=3x6:padding=2:color=white" $OUT/pairs.png
ffmpeg -v error -y -i "$OURS" -vf "fps=2,scale=220:-1" $OUT/f/%03d.png
ffmpeg -v error -y -i $OUT/f/%03d.png -vf "tile=8x5:padding=3:color=red" $OUT/sheet%d.png
ffmpeg -v error -y -i "$OURS" -vn -ac 1 -ar 48000 $OUT/ours.wav
rm -rf $OUT/sep && $WS/tools/deep-filter -D -o $OUT/sep $OUT/ours.wav >/dev/null 2>&1
$PY $HERE/ref_profile.py $OUT/ours.wav $OUT/sep/ours.wav | tee $OUT/profile.txt
ffmpeg -i "$OURS" -af ebur128=framelog=quiet:peak=true -f null - 2>&1 | grep -E " I:|Peak:" | head -2
ls $OUT/*.png
