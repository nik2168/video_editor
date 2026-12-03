#!/bin/sh
# time-freeze FINAL: 4K (2160x3840) 60 fps render with live progress, then sound, thumbnails and the upload kit. Works with no internet.
# usage (from anywhere):  sh src/hyperframes/videos/time-freeze/build/final4k.sh
# Safe to re-run: finished picture segments are kept, so it carries on where it stopped.
set -e
cd "$(dirname "$0")/.."
O=/Users/nikhilkoshal/Documents/video_editor/output/time-freeze; W=$O/final4k; MIX=$O/stems/time-freeze-mix.wav; OUT=$O/time-freeze.mp4
mkdir -p "$W"; [ -f "$MIX" ] || { echo "missing $MIX"; exit 1; }
echo "== 1/3 picture (about 1 h 20 m; the Mac is kept awake while this runs) =="
caffeinate -dims node build/final4k.cjs "$W"
echo "== 2/3 joining segments + sound =="
ls "$W"/chunks/c[0-9][0-9][0-9].mp4 | sed "s/^/file '/; s/$/'/" > "$W/list.txt"
ffmpeg -loglevel error -y -f concat -safe 0 -i "$W/list.txt" -i "$MIX" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
echo "== 3/3 thumbnails + kit =="
EVAL='(document.head.insertAdjacentHTML("beforeend","<style>.cap,#fps{display:none!important}</style>"),1)' PNG=1 node build/grab.cjs "$W/thumbs" "thumb&sub=8" 1.75 37.3 > "$W/thumbs.log" 2>&1 || echo "thumbnail stills failed (see $W/thumbs.log)"
[ -f "$W/thumbs/1.75.png" ] && ffmpeg -loglevel error -y -i "$W/thumbs/1.75.png" -q:v 2 "$O/thumbnail-1.jpg"
[ -f "$W/thumbs/37.3.png" ] && ffmpeg -loglevel error -y -i "$W/thumbs/37.3.png" -q:v 2 "$O/thumbnail-2.jpg"
INFO=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -show_entries format=duration -of csv=p=0 "$OUT" | tr '\n' ' ')
LUFS=$(ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
SIZE=$(du -h "$OUT" | cut -f1)
printf 'RENDERED: %s | %s | %s LUFS | %s | %s\n' "$OUT" "$INFO" "$LUFS" "$SIZE" "$(date '+%Y-%m-%d %H:%M')" > "$O/time-freeze.render.txt"
echo
echo "DONE"
cat "$O/time-freeze.render.txt"
echo "Upload kit in $O :"
echo "  time-freeze.mp4          the video (4K 60 fps)"
echo "  thumbnail-1.jpg          upload this one (thumbnail-2.jpg = dragonfly alternative)"
echo "  time-freeze.upload.txt   title, description, tags, pinned comment, notes"
