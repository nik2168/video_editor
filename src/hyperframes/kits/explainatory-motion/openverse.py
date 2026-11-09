"""Real recorded SFX from Openverse (free API, no key) into the shared library src/assets/sfx-library/.

    python3 src/hyperframes/kits/explainatory-motion/openverse.py <type> "<query>" [--n 4] [--max-dur 6] [--min-dur 0.1]

CC0 and CC BY only (house rule for audio: no SA, no NC). Each download lands in sfx-library/<type>/ and gets a row in
catalog.csv (file,type,source - the columns real-sfx reads as a sorted main pack) and a credit line in CREDITS.md.
Use real-sfx's type names (whoosh, hit, thump, riser, sub_drop, pop, click, chime, coin, water, glitch, ambience ...)
or your own role (drill, crack, steam, zap, machine) and pick it explicitly.
"""
import argparse, csv, json, urllib.parse, urllib.request
from pathlib import Path

LIB = Path(__file__).resolve().parents[3] / "assets/sfx-library"
UA = {"User-Agent": "CodeNik-video/1.0 (claude@mindcres.com)"}

ap = argparse.ArgumentParser()
ap.add_argument("type"); ap.add_argument("query")
ap.add_argument("--n", type=int, default=4); ap.add_argument("--max-dur", type=float, default=6.0); ap.add_argument("--min-dur", type=float, default=0.1)
a = ap.parse_args()

def get(url, tries=4):
    for k in range(tries):                       # the anonymous API is slow and times out now and then
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            if k == tries - 1: raise
            print(f"retry {k + 1}: {e}")

q = urllib.parse.urlencode({"q": a.query, "license": "cc0,by", "page_size": 20})
results = json.loads(get(f"https://api.openverse.org/v1/audio/?{q}"))["results"]
(LIB / a.type).mkdir(parents=True, exist_ok=True)
cat = LIB / "catalog.csv"
seen = {r["source"] for r in csv.DictReader(cat.open())} if cat.exists() else set()
new = []
for r in results:
    d = (r.get("duration") or 0) / 1000
    if r["license"] not in ("cc0", "by") or not (a.min_dur <= d <= a.max_dur) or r["foreign_landing_url"] in seen:
        continue
    ext = Path(urllib.parse.urlparse(r["url"]).path).suffix or ".mp3"
    rel = f"{a.type}/{r['id'][:8]}{ext}"
    try:
        (LIB / rel).write_bytes(get(r["url"]))
    except Exception as e:                       # a dead preview link: skip it
        print(f"skip {r['title']!r}: {e}"); continue
    new.append({"file": rel, "type": a.type, "source": r["foreign_landing_url"]})
    lic = "CC0" if r["license"] == "cc0" else f"CC BY {r.get('license_version', '')}".strip()
    with (LIB / "CREDITS.md").open("a") as f:
        f.write(f"- {rel}: \"{r['title']}\" by {r.get('creator') or 'unknown'}, {lic}, {r['foreign_landing_url']}\n")
    print(f"{lic:9} {d:5.2f}s {rel}  {r['title'][:60]}")
    if len(new) >= a.n: break
write_header = not cat.exists()
with cat.open("a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["file", "type", "source"])
    if write_header: w.writeheader()
    w.writerows(new)
print(f"{len(new)} new in {LIB / a.type}")
