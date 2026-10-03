#!/usr/bin/env bash
# Rebuild + export the final Rushborn brand kit into output/rushborn-brand/.
set -euo pipefail
cd "$(dirname "$0")"
OUT=../../../../output/rushborn-brand
mkdir -p "$OUT"
node build.mjs
for d in logo banner; do (cd "$d" && rm -rf snapshots && npx hyperframes snapshot --at 0.5 --no-end --describe false >/dev/null); done
cp logo/snapshots/frame-00-at-0.5s.png "$OUT/rushborn-avatar-800.png"
cp banner/snapshots/frame-00-at-0.5s.png "$OUT/rushborn-banner-2560x1440.png"
ffmpeg -loglevel error -y -i "$OUT/rushborn-banner-2560x1440.png" -q:v 2 "$OUT/rushborn-banner-2560x1440.jpg"
cp mark.svg "$OUT/rushborn-mark.svg"
CHROME="$(npx hyperframes browser path | tail -1)"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --default-background-color=00000000 \
  --window-size=150,150 --screenshot="$OUT/rushborn-watermark-150.png" "file://$PWD/watermark.html" 2>/dev/null
ls -la "$OUT"
