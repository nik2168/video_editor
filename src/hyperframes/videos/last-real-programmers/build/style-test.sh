#!/bin/zsh
# Render only the given sections back to back (default: s1-cold-open s3-tab-presser) to output/last-real-programmers/style-test.mp4,
# then restore the full index.html.
cd "$(dirname "$0")/.."
SS=($@); (( ${#SS} )) || SS=(s1-cold-open s3-tab-presser)
for S in $SS; do python3 build/section.py $S build/shotlists/$S.json >/dev/null; done
python3 build/assemble.py >/dev/null
(cd ../../../.. && .venv/bin/python src/hyperframes/videos/last-real-programmers/build/sfx.py >/dev/null) && python3 build/assemble.py >/dev/null
cp index.html build/index.full.html
python3 - $SS <<'PY'
import re, sys
s = open('index.html').read()
hosts = re.findall(r'      <div id="el-[^"]+".*?</div>\n', s, re.S)
keep = [h for h in hosts if any(f'el-{k}"' in h for k in sys.argv[1:])]
t = 0.0
for h in hosts:
    if h not in keep: s = s.replace(h, ''); continue
    d = float(re.search(r'data-duration="([\d.]+)"', h).group(1))
    s = s.replace(h, re.sub(r'data-start="[\d.]+"', f'data-start="{t:.3f}"', h, 1)); t += d
s = re.sub(r'(id="root" data-composition-id="main" data-start="0" data-duration=")[\d.]+', r'\g<1>' + f'{t:.3f}', s)
s = re.sub(r'\n      <!-- Music bed.*?</audio>', '', s, flags=re.S)
open('index.html', 'w').write(s)
PY
mkdir -p ../../../../output/last-real-programmers
npx --yes hyperframes@0.8.212 render -w 2 -o ../../../../output/last-real-programmers/style-test.mp4 --quiet 2>&1 | grep -iE "error" | head -3
cp build/index.full.html index.html
