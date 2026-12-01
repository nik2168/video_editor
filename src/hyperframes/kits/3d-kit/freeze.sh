#!/bin/sh
# sh freeze.sh <slug>   video is final: turn its kit code links into copies, so later kit changes can't alter it (models/textures stay linked)
set -e; A=$(cd "$(dirname "$0")/../../videos/$1/assets" && pwd -P); n=0
for f in "$A"/*.js; do [ -L "$f" ] || continue; cp "$f" "$f.tmp"; rm "$f"; mv "$f.tmp" "$f"; n=$((n+1)); done; echo "froze $n files in $A"
