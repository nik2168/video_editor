"""List every assets/... path the shot lists use and say which are missing (run before section.py/assemble.py).
usage: python3 build/check_assets.py [--drop]   (--drop removes meme/pics/photos/wins entries whose file is missing and blanks a missing graph photo)"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
drop = "--drop" in sys.argv
missing = set()
def walk(o):
    if isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
    elif isinstance(o, str) and o.startswith("assets/"):
        yield o
def ok(p): return (ROOT / p).exists()
for f in sorted((ROOT / "build/shotlists").glob("*.json")):
    rows = json.loads(f.read_text())
    for p in walk(rows):
        if not ok(p): missing.add(p); print(f"{f.stem}: MISSING {p}")
    if drop:
        for r in rows:
            o = r[2] if len(r) > 2 else {}
            for k in ("meme", "pics", "photos", "wins"):
                if k in o: o[k] = [x for x in o[k] if ok(x.get("img", ""))]
            if o.get("photo") and not ok(o["photo"]["img"]): o.pop("photo")
        f.write_text(json.dumps(rows, indent=1, ensure_ascii=False))
print(f"{len(missing)} missing" + (" (dropped)" if drop and missing else ""))
