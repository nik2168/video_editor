#!/bin/sh
# mk-landscape.sh <project-dir>  ->  <project>/landscape/ : a 16:9 page for a 9:16 Three.js Rushborn Short.
# The scene keeps its vertical FOV (scene.js: LAND from <html data-ar="16x9">), so the old 9:16 frame is
# exactly the centre strip of the 16:9 frame: every HTML overlay keeps its portrait px and is zoomed
# (1080/1920 = .5625) into that strip. Captions get a bigger font so they still read on a TV.
# Render: cd <project>/landscape && npx hyperframes render --browser-gpu -w 1 -o <out>.mp4
set -e
P=$(cd "$1" && pwd); L=$P/landscape; mkdir -p "$L"
ln -sfn ../assets "$L/assets"
cp "$P/hyperframes.json" "$L/"; [ -f "$P/package.json" ] && cp "$P/package.json" "$L/"
sed -e 's/data-resolution="portrait"/data-resolution="landscape"/' \
    -e 's/<html lang="en"/<html lang="en" data-ar="16x9"/' \
    -e 's/width=1080, height=1920/width=1920, height=1080/' \
    -e 's/width:1080px;height:1920px/width:1920px;height:1080px/g' \
    -e 's/data-width="1080" data-height="1920"/data-width="1920" data-height="1080"/' \
    -e 's/id="gl" width="1080" height="1920"/id="gl" width="1920" height="1080"/' \
    -e 's#</style>#/* 16:9 (mk-landscape.sh): overlays live in the centre 9:16 strip */\
\#root > :not(\#gl):not(\#blk):not(audio){zoom:.5625;margin-left:1166px}\
.cap{left:-430px!important;width:1880px!important}\
.cap span{font-size:112px!important}\
</style>#' "$P/index.html" > "$L/index.html"
# per-Short overrides (bigger dials etc.): <project>/landscape.css, one line, appended to the style block
if [ -f "$P/landscape.css" ]; then sed -i "" "s|</style>|$(tr -d '\n' < "$P/landscape.css")</style>|" "$L/index.html"; fi
grep -q 'data-ar="16x9"' "$L/index.html" && grep -q 'data-width="1920"' "$L/index.html" && echo "ok $L"
