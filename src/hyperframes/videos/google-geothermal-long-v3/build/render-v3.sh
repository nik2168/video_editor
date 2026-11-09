#!/bin/zsh
# Full build for google-geothermal-long-v3 (Rushborn cut: no channel ident, blue accent, Qwen/Mark voice).
# The voice step is the long one (~1 h for ~8 min of audio) and must run alone - 8 GB fits one model,
# so stop the TTS playground first. Sentences are cached by content hash, so re-running is cheap.
#   zsh build/render-v3.sh            # everything
#   zsh build/render-v3.sh --no-voice # skip voice + transcription, rebuild picture and sound only
set -e
cd "$(dirname "$0")/.."
PROJ=$(pwd)
REPO=$(cd ../../../.. && pwd)
SLUG=google-geothermal-long-v3
OUT=$REPO/output/$SLUG
REL=src/hyperframes/videos/$SLUG
SECTIONS=$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('build/sections.json'))))")
mkdir -p "$OUT"

if [[ "$1" != "--no-voice" ]]; then
  (cd "$REPO" && make stop-playground >/dev/null 2>&1 || true)
  (cd "$REPO" && .venv/bin/python $REL/build/voice.py)
  python3 build/words.py                     # small.en -> cue resolution
  python3 build/words.py --model medium.en    # medium.en -> captions
fi

python3 build/check_cues.py                  # a cue not in the script can never resolve
for S in $SECTIONS; do python3 build/section.py $S build/shotlists/$S.json; done
python3 build/assemble.py                    # pass 1: sections.timeline.json + build/shots/*.json
(cd "$REPO" && .venv/bin/python $REL/build/sfx.py)
python3 build/music.py
python3 build/assemble.py                    # pass 2: inline the sfx stems + music bed

npm run check
npx --yes hyperframes@0.8.212 render -w 2 -o "$OUT/$SLUG-raw.mp4" --quiet
(cd "$OUT" && "$REPO/src/tools/master-loudness.sh" $SLUG-raw.mp4 $SLUG.mp4)
python3 build/srt.py
echo "done -> $OUT/$SLUG.mp4"
