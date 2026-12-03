#!/bin/sh
# build/sheet.sh <name> t1 t2 ... -> /tmp/tf-<name>/sheet.jpg (contact sheet, 6 per row, 360 px wide tiles)
n=$1; shift; out=/tmp/tf-$n; rm -rf $out; TMO=90000 node "$(dirname $0)/grab.cjs" $out "${Q:-}" "$@" 2>&1 | grep -v "404\|PCFSoft\|^/tmp" ; i=0; for t in "$@"; do i=$((i+1)); mv "$out/$t.jpg" "$out/$(printf %03d $i).jpg"; done
ffmpeg -loglevel error -y -pattern_type glob -i "$out/*.jpg" -vf "scale=360:-1,tile=6x$(( ($# + 5) / 6 ))" -q:v 3 $out/sheet.jpg && echo $out/sheet.jpg
