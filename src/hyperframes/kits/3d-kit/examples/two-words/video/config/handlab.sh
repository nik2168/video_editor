#!/bin/zsh
# handlab.sh <name> "<extra query>" t...   front / back / right / left / bottom views of the phone grip, one row per view (debug, flat light)
cd /Users/nikhilkoshal/Documents/video_editor/src/hyperframes; V=../../videos/two-words/iterations/v4/lab; n=$1; q=$2; shift 2; mkdir -p $V; i=0; ins=()
for c in "0,-0.02,0.26,62" "0,-0.02,-0.3,55" "0.24,-0.06,0.16,50" "-0.24,-0.06,0.16,50" "0,-0.26,0.16,50"; do node kits/3d-kit/grab.cjs videos/two-words $V/$n-$i "camph=$c&clean&dbglight&$q" $@ >/dev/null || exit 1; ins+=(-i $V/$n-$i/sheet.jpg); i=$((i+1)); done
if [ $# -gt 1 ]; then ffmpeg -v error -y $ins -filter_complex vstack=inputs=5 $V/$n.jpg; else for k in 0 1 2 3 4; do ins[$((k*2+2))]=$V/$n-$k/$1.jpg; done; ffmpeg -v error -y $ins -filter_complex "[0]scale=360:-2[a];[1]scale=360:-2[b];[2]scale=360:-2[c];[3]scale=360:-2[d];[4]scale=360:-2[e];[a][b][c][d][e]hstack=inputs=5" $V/$n.jpg; fi; echo $V/$n.jpg
