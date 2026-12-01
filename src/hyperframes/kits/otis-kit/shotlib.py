"""Shot-list helpers: a video's build/shots.py does `from shotlib import *`, fills CH = {"01-hook": (title, [shots])} and calls write(CH, dir). See edit.md for shot fields."""
import json
from pathlib import Path
R, I, M = "assets/rec/", "assets/img/", "assets/memes/"
def F(at, src, frm=None, **k): return {"type": "float", "at": at, "src": R + src, **({"from": frm} if frm else {}), **k}
def C(at, *lines, **k): return {"type": "cap", "at": at, "lines": list(lines), **k}
def meme(at, f, w=.34): return {"type": "meme", "at": at, "src": M + f, "w": w}
def intro(at, img, name, by): return {"type": "icons", "at": at, "bg": "grad", "icons": [{"src": f"{I}{img}.png", "label": name, "sub": by}]}
L = lambda t, at=None: {"text": t, "at": at or t.replace("_", "")}


def write(CH, d):
    d = Path(d); d.mkdir(parents=True, exist_ok=True)
    for n, (t, s) in CH.items(): (d / f"{n}.json").write_text(json.dumps({"title": t, "shots": s}, indent=1))
