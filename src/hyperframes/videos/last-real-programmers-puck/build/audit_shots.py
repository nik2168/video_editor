"""v3 shot audit: black-gap risks (a full meme clip or b-roll ending before its shot), nested cues after a shot ends, meme reuse, longest gap between memes.
usage: python3 build/audit_shots.py"""
import json, subprocess
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
dur = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)
D = {}
def cd(p):
    if p not in D: D[p] = dur(p)
    return D[p]
uses, problems = Counter(), []
for s in json.loads((ROOT / "build/sections.json").read_text()):
    sid = s["id"]; shots = json.loads((ROOT / f"build/shots/{sid}.json").read_text())
    memes_t = []
    for i, x in enumerate(shots):
        L = x["end"] - x["t"]
        g = x.get("gv")
        if g:
            uses["gv:" + g["src"]] += 1; memes_t.append(x["t"])
            a = g.get("at", x["t"]); gl = min(g.get("dur", 3), cd(ROOT / f"assets/gif/{g['src']}.mp4") - 0.05)
            covered = x["type"] not in ("blank",) or x.get("bv") or x.get("em") or x.get("bh") or x.get("tags") or x.get("co")
            if g.get("full") and not covered and (a - x["t"] > 0.25 or a + gl < x["end"] - 0.25):
                problems.append(f"{sid} #{i} gv {g['src']} shows {a - x['t']:.2f}..{a + gl - x['t']:.2f} of a {L:.2f} s blank shot")
        if x.get("bv"):
            b = cd(ROOT / f"assets/broll/{x['bv']}.mp4")
            if b < min(L, 9.8) - 0.1: problems.append(f"{sid} #{i} b-roll {x['bv']} {b:.1f} s < shot {L:.1f} s")
        for c in x.get("co", []): uses["co:" + c["img"]] += 1; memes_t.append(c["at"])
        if x["type"] == "mm": uses["mm:" + x["img"]] += 1; memes_t.append(x["t"])
        def walk(o, path=""):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("at", "labAt") and isinstance(v, (int, float)) and v > x["end"] + 0.01 and v < 999:
                        problems.append(f"{sid} #{i} {path}.{k}={v:.2f} after the shot ends ({x['end']:.2f})")
                    else: walk(v, path + "." + k)
            elif isinstance(o, list):
                for k, v in enumerate(o): walk(v, f"{path}[{k}]")
        walk({k: v for k, v in x.items() if k not in ("t", "end")})
        if L > 6.5 and not x.get("em"): problems.append(f"{sid} #{i} {x['type']} holds {L:.1f} s")
    ts = sorted(memes_t) + [shots[-1]["end"]]
    gaps = [b - a for a, b in zip([0] + ts, ts)]
    print(f"{sid}: {len(memes_t)} memes, longest gap {max(gaps):.1f} s")
print("\n".join(problems) or "no problems")
print("reused:", [k for k, n in uses.items() if n > 1] or "none")
