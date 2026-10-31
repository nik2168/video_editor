#!/bin/zsh
# Render only section $1 (default s1-cold-open) to output/ai-bubble-pop/style-test.mp4, then restore the full index.html.
cd "$(dirname "$0")/.."
S=${1:-s1-cold-open}
python3 build/section.py $S build/shotlists/$S.json >/dev/null && python3 build/assemble.py >/dev/null
(cd ../../../.. && .venv/bin/python src/hyperframes/videos/ai-bubble-pop/build/sfx.py >/dev/null) && python3 build/assemble.py >/dev/null
cp index.html build/index.full.html
python3 - "$S" <<'PY'
import re, sys
s = open('index.html').read()
hosts = re.findall(r'      <div id="el-[^"]+".*?</div>\n', s, re.S)
keep = [h for h in hosts if f'el-{sys.argv[1]}"' in h][0]
for h in hosts:
    if h is not keep: s = s.replace(h, '')
keep2 = re.sub(r'data-start="[\d.]+"', 'data-start="0.000"', keep, 1)
s = s.replace(keep, keep2)
d = re.search(r'data-duration="([\d.]+)"', keep).group(1)
s = re.sub(r'(id="root" data-composition-id="main" data-start="0" data-duration=")[\d.]+', r'\g<1>' + d, s)
s = re.sub(r'\n      <!-- Music bed.*?</audio>', '', s, flags=re.S)
open('index.html', 'w').write(s)
PY
npx --yes hyperframes@0.8.212 render -w 2 -o ../../../../output/ai-bubble-pop/style-test.mp4 --quiet 2>&1 | grep -iE "error" | head -3
cp build/index.full.html index.html
