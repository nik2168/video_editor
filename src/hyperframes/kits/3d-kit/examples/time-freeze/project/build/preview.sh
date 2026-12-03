#!/bin/sh
# build/preview.sh <name> <t0> <t1> [fps=15] [sub=4] -> output/time-freeze/<name>.mp4 (silent picture preview via grab.cjs)
n=$1; t0=$2; t1=$3; fps=${4:-15}; sub=${5:-4}; out=/tmp/tf-prev-$n; rm -rf $out; mkdir -p $out
ts=$(python3 -c "print(' '.join(f'{$t0+i/$fps:.4f}' for i in range(int(($t1-$t0)*$fps))))")
TMO=180000 node "$(dirname $0)/grab.cjs" $out "sub=$sub" $ts > $out/log.txt 2>&1
ls $out/*.jpg | sort -t/ -k4 -n > $out/list.txt
i=0; for f in $(cat $out/list.txt); do i=$((i+1)); mv "$f" "$out/f$(printf %05d $i).jpg"; done
mkdir -p ../../../../output/time-freeze
ffmpeg -loglevel error -y -framerate $fps -i $out/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 ../../../../output/time-freeze/$n.mp4 && echo output/time-freeze/$n.mp4
