#!/bin/sh
# sh new.sh <slug>   new 3D project linked to this kit, plus videos/<slug>/
set -e; K=$(cd "$(dirname "$0")" && pwd -P); R=$(cd "$K/../../../.." && pwd -P)
case "$1" in ""|*[!a-z0-9-]*) echo "usage: sh new.sh <slug> (a-z 0-9 -)"; exit 1;; esac
P=$K/../../videos/$1; [ -e "$P" ] && { echo "$P exists"; exit 1; }
cp -R "$K/template" "$P"; mkdir -p "$P/assets/voice" "$P/assets/proof" "$P/renders" "$R/videos/$1/iterations" "$R/videos/$1/config" "$R/videos/$1/assets/voice" "$R/videos/$1/thumbnails"
for f in "$K"/js/*.js; do ln -s "../../../kits/3d-kit/js/$(basename "$f")" "$P/assets/"; done
for d in "$K"/assets/*; do ln -s "../../../kits/3d-kit/assets/$(basename "$d")" "$P/assets/"; done
echo "$P"
