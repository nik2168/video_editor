"""One stem of real recorded sounds (src/assets/sfx-library, see its catalog.csv for sources) from the resolved shot list.
usage: .venv/bin/python src/hyperframes/videos/rate-limiter-60s/build/sfx.py   (then build/assemble.py)  -> assets/sfx/s1.wav"""
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT.parents[2] / "assets/sfx-library"
SR = 48000
S = {"pop": "pop/0f2793da", "pop2": "pop/57fc1a1b", "swish": "whoosh/f1dc6045", "cam": "whoosh/7843f159", "coin": "coin/4999927c",
     "hit": "hit/210a2965", "thump": "thump/47aa1d50", "click": "click/c282a8c6"}
_c = {}


def load(name, dur):
    if name not in _c:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(LIB / (S[name] + ".mp3")), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
        _c[name] = a / (np.abs(a).max() or 1)  # library levels vary: peak-match, the cue sets the level
    a = _c[name][: int(dur * SR)].copy()
    f = min(len(a), int(0.08 * SR))
    a[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    return a


sh = json.loads((ROOT / "build/shots/s1.json").read_text())[0]
D = sh["end"]
cues = []  # (sound, t, gain, dur)
cues += [("cam", k["at"] - 0.05, 0.14, 0.7) for k in sh["cam"][1:]]
cues += [("pop", l["at"], 0.3, 0.4) for l in sh["lit"]]
cues += [("swish", p["at"], 0.13, 0.5) for p in sh["pk"]]
for g in sh["wl"]:
    c = g.get("cls", "")
    if "stamp" in c: cues += [("hit", g["at"], 0.5, 0.7), ("thump", g["at"], 0.4, 0.6)]
    elif c.startswith("sym"): cues.append(("hit" if "ok" not in c else "pop2", g["at"], 0.34, 0.4))
    else: cues.append(("click", g["at"], 0.25, 0.3))
b = sh["bucket"]
cues += [("coin", k["at"], 0.3, 0.6) for k in b["take"] + b["refill"]]
cues += [("coin", b["empty"]["at"] + i * 0.08, 0.2, 0.3) for i in range(6)]
cues += [("swish", w["at"], 0.18, 0.5) for w in b["wins"]]
cues += [("pop2", c["at"], 0.3, 0.4) for c in sh["clips"]]
cues += [("pop2", g["at"], 0.26, 0.4) for g in sh["tags"]]
out = np.zeros((int((D + 2) * SR), 2), dtype=np.float32)
for name, t, g, d in cues:
    a = load(name, d) * g
    i = max(0, int(t * SR))
    out[i:i + len(a)] += a[: len(out) - i]
out = out[: int(D * SR)]
pk = float(np.abs(out).max() or 1)
if pk > 0.9: out *= 0.9 / pk
sf.write(str(ROOT / "assets/sfx/s1.wav"), out, SR, subtype="PCM_16")
print(f"{len(cues)} cues, peak {20 * np.log10(pk):.1f} dBFS")
