"""build/events.json -> a typed cue list for the real-sfx skill (foley moments only; the bed, reveals, letter tocks and
counters stay synthesized in sound.py).

    python3 src/hyperframes/kits/explainatory-motion/realcues.py <project>   -> <project>/build/real/events.json
Also prints the real_types list to put in build/sound.json so sound.py mutes the synth versions.
"""
import json, sys
from pathlib import Path

P = Path(sys.argv[1])
EV = json.loads((P / "build/events.json").read_text())["events"]
MAP = {   # our event type -> (real-sfx kind, len, gain)
    "whoosh": ("whoosh", None, 1.0), "whoosh_down": ("whoosh", 0.8, 0.8), "fly": ("whoosh", 0.4, 0.7), "swish": ("whoosh", 0.35, 0.6),
    "thump": ("thump", None, 1.0), "land": ("thump", None, 0.9), "sign_land": ("thump", None, 1.0), "brick": ("thump", None, 0.6),
    "pop": ("pop", None, 0.8), "cash": ("coins", None, 1.0),
    "crack": ("crack", None, 1.0), "hiss": ("steam", None, 0.9), "zap": ("zap", None, 1.0), "drill": ("drill", None, 0.9), "flow": ("water", None, 0.7),
}
out = []
for e in EV:
    k = e["type"]
    if k == "cut" and e.get("kind", "").startswith("whip"):
        out.append({"t": round(e["t"] - 0.12, 3), "type": "whoosh", "len": 0.55}); continue
    if k not in MAP: continue
    kind, ln, g = MAP[k]
    c = {"t": round(e["t"], 3), "type": kind, "g": g}
    ln = ln or e.get("dur") or ((e["t1"] - e["t"]) if e.get("t1") else None)
    if ln: c["len"] = round(ln, 3)
    out.append(c)
(P / "build/real").mkdir(parents=True, exist_ok=True)
(P / "build/real/events.json").write_text(json.dumps(out, indent=0))
types = sorted({k for k in MAP} | {"cut"})
print(f"{len(out)} cues -> {P / 'build/real/events.json'}")
print("real_types:", json.dumps(types))
