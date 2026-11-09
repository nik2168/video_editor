"""One stem of real recorded sounds (src/assets/sfx-library, credits in its CREDITS.md), cued from the voice words.
usage: .venv/bin/python src/hyperframes/videos/kafka-topic-60s/build/sfx.py   (then build/assemble.py)  -> assets/sfx/s1.wav"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT.parents[2] / "assets/sfx-library"
SR, VO = 48000, 0.15
D = json.loads((ROOT / "build/sections.timeline.json").read_text())[0]["duration"]
S = {"pop": "pop/0f2793da", "pop2": "pop/57fc1a1b", "swish": "whoosh/f1dc6045", "cam": "whoosh/7843f159", "coin": "coin/4999927c",
     "hit": "hit/210a2965", "thump": "thump/47aa1d50", "click": "click/c282a8c6"}
words = [(w["start"] + VO, re.sub(r"[^a-z0-9']", "", w["text"].lower())) for w in json.loads((ROOT / "assets/voice/s1-words.json").read_text())]


def at(phrase, after=0):
    q = [re.sub(r"[^a-z0-9']", "", p.lower()) for p in phrase.lower().split()]
    for i in range(len(words)):
        t, w = words[i]
        if t < after - 0.001:
            continue
        if [x for _, x in words[i:i + len(q)]] == q:
            return t
    raise SystemExit(f"cue not found: {phrase}")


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


cues = []
for p in ("here are", "a producer", "every event", "a consumer", "mistake 1", "mistake 2", "the fix", "and because", "kafka keeps"):  # scene changes
    cues.append(("cam", at(p) - 0.15, 0.14, 0.7))
for p in ("appends", "lands", "processed twice", "rewind", "replay"):  # flight dots
    cues.append(("swish", at(p), 0.13, 0.5))
for p in ("topic", "partitions", "consumer", "auto-commit", "commit", "work", "the fix"):  # cards and pills
    cues.append(("pop", at(p), 0.28, 0.4))
cues += [("coin", at("012.") + i * 0.36, 0.28, 0.45) for i in range(3)]                      # offsets 0,1,2 counted
cues += [("coin", at("commits its offset") + 0.2, 0.24, 0.4), ("coin", at("committing") + 0.25, 0.24, 0.4)]  # committed blips
cues += [("hit", at("crashes") + 0.15, 0.36, 0.4), ("pop2", at("another consumer"), 0.3, 0.4), ("hit", at("processed twice"), 0.4, 0.55)]
cues += [("hit", at("crash before", at("mistake 2")) + 0.1, 0.36, 0.4), ("thump", at("Data lost"), 0.4, 0.6), ("hit", at("Data lost"), 0.5, 0.7)]
cues += [("pop2", at("nothing was done"), 0.3, 0.4)]
cues += [("click", at("the fix") + i * 0.34, 0.26, 0.3) for i in range(2)]                    # fix step clicks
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
