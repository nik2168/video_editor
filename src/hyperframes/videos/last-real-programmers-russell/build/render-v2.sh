#!/bin/zsh
# v2: re-render every 3D section clip, then the full video, then master. One job at a time, -w 2.
set -e
cd "$(dirname "$0")/.."
REPO=$(cd ../../../.. && pwd)
OUT=$REPO/output/last-real-programmers-russell
for S in $(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('build/sections.json'))))"); do
  python3 ../../kits/explainatory-motion/assemble.py em3d/$S >/dev/null
  (cd em3d/$S && npx --yes hyperframes@0.8.212 render -w 2 -o ../../assets/em/$S.mp4 --quiet 2>&1 | grep -iE "error" | head -3 || true)
  echo "em $S $(ffprobe -v error -show_entries format=duration -of csv=p=0 assets/em/$S.mp4)"
done
for S in $(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('build/sections.json'))))"); do python3 build/section.py $S build/shotlists/$S.json >/dev/null; done
python3 build/assemble.py >/dev/null
(cd $REPO && .venv/bin/python src/hyperframes/videos/last-real-programmers-russell/build/sfx.py >/dev/null)
python3 build/assemble.py >/dev/null
npx --yes hyperframes@0.8.212 render -w 2 -o $OUT/last-real-programmers-russell-raw.mp4 --quiet 2>&1 | grep -iE "error" | head -3 || true
cd $OUT && $REPO/src/tools/master-loudness.sh last-real-programmers-russell-raw.mp4 last-real-programmers-russell.mp4 2>&1 | tail -1
ffprobe -v error -show_entries format=duration -of csv=p=0 last-real-programmers-russell.mp4
echo DONE
