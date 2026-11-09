"""Mix each section's sound-effect cues into one stem: assets/sfx/<id>.wav (48 kHz stereo).

usage: .venv/bin/python src/hyperframes/videos/last-real-programmers-russell/build/sfx.py   (then build/assemble.py)

Cues live in each build/src/<id>.html inside <!--@SFX [...] --> as [sound, when, offset, volume, repeat?]:
  sound   file stem in assets/sfx/kit (glass-tick, pop-soft, error, ...)
  when    a list of spellings to try in order, or a spoken phrase ("rate limiter"; "wrong#2" = 2nd occurrence; "^five" = end of the word) resolved from
          assets/voice/<id>-words.json exactly like RL.cues in kit.js, or a number (local seconds; negative = from the end)
  offset  seconds added to it;  volume  linear gain;  repeat  [count, interval] (optional)
Kit files are CC0/Pixabay/house-synth (see the workspace kit).
"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "assets/sfx/kit"
SR = 48000
_cache = {}


def load(name):
    if name not in _cache:
        f = next(KIT.glob(name + ".*"))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        _cache[name] = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    return _cache[name]


def norm(w):
    w = re.sub(r"[^a-z0-9.']", "", w.lower().replace("’", "'"))
    return re.sub(r"\.$", "", w)


def resolver(words, vo, D):
    toks = [(w["start"] + vo, w["end"] + vo, norm(w["text"])) for w in words]

    def when(spec):
        if isinstance(spec, list):  # alternative spellings: first one that resolves
            for alt in spec:
                try:
                    return when(alt)
                except SystemExit:
                    pass
            raise SystemExit(f"sfx cue not found: {spec!r}")
        if isinstance(spec, (int, float)):
            return D + spec if spec < 0 else spec
        end = spec.startswith("^")
        spec = spec.lstrip("^")
        nth = 1
        if "#" in spec:
            spec, n = spec.split("#")
            nth = int(n)
        q = [norm(x) for x in spec.split()]
        hits = 0
        for i in range(len(toks)):
            if all(i + k < len(toks) and toks[i + k][2] == x for k, x in enumerate(q)):
                hits += 1
                if hits == nth:
                    return toks[i + len(q) - 1][1] if end else toks[i][0]
        raise SystemExit(f"sfx cue not found: {spec!r} #{nth}")
    return when


timeline = {r["id"]: r for r in json.loads((ROOT / "build/sections.timeline.json").read_text())}
sections = json.loads((ROOT / "build/sections.json").read_text())
for s in sections:
    sid = s["id"]
    src = ROOT / f"build/src/{sid}.html"
    row = timeline.get(sid)
    if not src.exists() or not row or not row.get("duration"):
        continue
    m = re.search(r"<!--@SFX(.*?)-->", src.read_text(), re.S)
    cues = json.loads(m.group(1)) if m else []
    sj = ROOT / f"build/shots/{sid}.json"  # story mode: sound follows the shot list; hard cuts stay silent (edit.md §5)
    for i, sh in enumerate(json.loads(sj.read_text()) if sj.exists() else []):
        if i and (sh["type"] in ("date", "word", "chap") or sh.get("sw")):
            cues.append(["swish" if sh["type"] == "chap" else "whoosh-short", sh["t"] - 0.08, 0, 0.32])
        if sh["type"] == "ident":
            cues.append(["chime", sh["t"] + 0.3, 0, 0.5])
        if sh["type"] == "stat":
            cues.append(["sub-hit", sh.get("at", sh["t"] + 0.1) - 0.05, 0, 0.42])
        for g in sh.get("tags", []):
            cues.append(["impact-bass-1", g["at"], 0, 0.3] if (g.get("cls") or "").startswith("stamp") else ["pop-soft", g["at"], 0, 0.3])
        for g in sh.get("co", []):  # cutouts slide in from an edge
            cues.append(["swish-soft", g["at"] - 0.04, 0, 0.24])
        for g in sh.get("stk", []) + [it for it in sh.get("items", []) if sh["type"] == "lgs" and "at" in it]:
            cues.append(["pop-soft", g["at"], 0, 0.26])
        if sh.get("gv"):
            cues.append(["pop-hi", sh["gv"].get("at", sh["t"]), 0, 0.3])
        for g in sh.get("xx", []):
            cues.append(["error", g["at"], 0, 0.2])
        for g in sh.get("ring", []) + sh.get("arw", []):
            cues.append(["swish-soft", g["at"], 0, 0.2])
        if sh.get("glitch"):  # last-real-programmers-russell: glitch cut, logo stamps, diagram build
            cues.append(["glitch", sh["t"] - 0.02, 0, 0.32])
        for g in sh.get("lg", []):
            cues.append(["pop-lo", g["at"], 0, 0.3])
        for g in sh.get("nodes", []):
            if g["at"] > sh["t"] + 0.1: cues.append(["pop-soft", g["at"], 0, 0.26])
        for g in sh.get("edges", []):
            if g["at"] > sh["t"] + 0.1: cues.append(["swish-soft", g["at"], 0, 0.18])
        for g in sh.get("snap", []):
            cues.append(["error", g["at"], 0, 0.22])
        for g in sh.get("hl", []):
            cues.append(["tick", g["at"], 0, 0.16])
    if not cues:
        continue
    D = row["duration"]
    when = resolver(json.loads((ROOT / f"assets/voice/{sid}-words.json").read_text()), s.get("pre", 0.4), D)
    out = np.zeros((int((D + 2) * SR), 2), dtype=np.float32)
    n = 0
    for c in cues:
        name, w, off, vol = c[:4]
        rep = c[4] if len(c) > 4 else [1, 0]
        t0 = when(w) + off
        clip = load(name) * vol
        for k in range(rep[0]):
            a = int((t0 + k * rep[1]) * SR)
            if a < 0 or a >= len(out):
                continue
            b = min(len(out), a + len(clip))
            out[a:b] += clip[: b - a]
            n += 1
    out = out[: int(D * SR)]
    peak = float(np.abs(out).max() or 1)
    if peak > 0.98:
        out *= 0.98 / peak
    sf.write(str(ROOT / f"assets/sfx/{sid}.wav"), out, SR, subtype="PCM_16")
    print(f"{sid}: {n} hits, peak {20 * np.log10(peak):.1f} dBFS")
