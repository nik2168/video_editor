"""Mix each section's sound-effect cues into one stem: assets/sfx/<id>.wav (48 kHz stereo).

usage: .venv/bin/python src/hyperframes/videos/google-geothermal-long-v3/build/sfx.py   (then build/assemble.py)

Cues live in each build/src/<id>.html inside <!--@SFX [...] --> as [sound, when, offset, volume, repeat?]:
  sound   file stem in assets/sfx/kit (glass-tick, pop-soft, error, ...)
  when    a list of spellings to try in order, or a spoken phrase ("rate limiter"; "wrong#2" = 2nd occurrence; "^five" = end of the word) resolved from
          assets/voice/<id>-words.json exactly like RL.cues in kit.js, or a number (local seconds; negative = from the end)
  offset  seconds added to it;  volume  linear gain;  repeat  [count, interval] (optional);  dur  trim to this many seconds with a fade (optional)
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
        if sh.get("glitch"):  # last-real-programmers: glitch cut, logo stamps, diagram build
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
        # cutaway kit (kits/cutaway): ref-style sound on the visible actions; hard cuts stay silent
        T = sh["type"]
        if T == "lava":
            cues += [["whoosh-big", sh["t"] - 0.05, 0, 0.5], ["thump", sh["t"] + 0.02, 0, 0.45]]
        for b in sh.get("bores", []):
            if b.get("at") is not None:
                cues.append(["drill", b["at"], 0, 0.32, [1, 0], b.get("dur", 2.5)])
        for g in sh.get("objs", []) + ([sh["prop"]] if sh.get("prop") and sh["prop"].get("at") is not None else []):
            if g.get("at") is not None and g["at"] > sh["t"] + 0.05: cues.append(["pop-lo", g["at"], 0, 0.3])
        for g in sh.get("labs", []) + sh.get("nums", []) + sh.get("pins", []):
            if g.get("at") is not None: cues.append(["pop-soft", g["at"], 0, 0.3])
        for g in sh.get("brk", []):
            cues.append(["swish-soft", g["at"], 0, 0.22])
        for g in sh.get("fl", []):
            cues.append(["whoosh-big", g["at"] - 0.05, 0, 0.32])
        if sh.get("cracks"):
            cues.append(["crack", sh["cracks"]["at"], 0, 0.4])
        if sh.get("night"):
            cues.append(["swish-soft", sh["night"]["at"], 0, 0.2])
        if sh.get("gauge") and sh["gauge"].get("at") is not None:
            cues.append(["tick", sh["gauge"]["at"], 0, 0.18, [6, 0.4]])
        if T == "map":
            for k in sh.get("cam", [])[1:]:
                cues.append(["whoosh-short", k["at"], 0, 0.3])
        if T == "planet" and sh.get("rays"):
            cues.append(["riser", sh["rays"]["at"], 0, 0.22, [1, 0], 1.6])
        if T == "cbars":
            for k, it in enumerate(sh.get("items", [])):
                cues.append(["tick", it.get("at", sh["t"] + 0.3 + k * 0.25), 0, 0.22])
        if T in ("news", "paper") or sh.get("quote"):
            cues.append(["swish", sh["t"] + 0.05, 0, 0.22])
        if T == "blue" and sh.get("aim"):
            cues.append(["swish-soft", sh["aim"].get("at", sh["t"] + 0.4), 0, 0.2])
        for g in sh.get("meme", []):
            cues.append(["pop-hi", g.get("at", sh["t"] + 0.2), 0, 0.3])
        for g in sh.get("pics", []) + sh.get("photos", []):
            cues.append(["pop-soft", g.get("at", sh["t"] + 0.15), 0, 0.28])
        for g in sh.get("bh", []):
            cues.append(["pop-lo", g.get("at", sh["t"] + 0.1), 0, 0.3])
        if T == "graph":
            if sh.get("chart"): cues.append(["swish-soft", sh["chart"]["at"] + 0.4, 0, 0.2])
            for g in sh.get("notes", []): cues.append(["tick", g["at"], 0, 0.2])
            for g in sh.get("circles", []): cues.append(["swish-soft", g["at"], 0, 0.2])
        if T == "stack":
            for k, l in enumerate(sh.get("layers", [])): cues.append(["pop-soft", l.get("at", sh["t"] + 0.2 + k * 0.25), 0, 0.26])
        if T == "endcard":
            cues.append(["chime", sh["t"] + 0.25, 0, 0.45])
        if T == "loop":  # v2: the loop is split into punch-in shots; a stage only sounds in the shot where it happens
            t0, b, sp, bm = sh["t"], sh.get("boil", sh["t"] + 1), sh.get("spin", sh["t"] + 2), sh.get("boom", sh["t"] + 3)
            if (sh.get("push") or [1])[0] == 1: cues.append(["water", t0 + 0.2, 0, 0.18, [1, 0], 2.5])
            if t0 + 0.2 < b < sh["end"]: cues.append(["steam", b, 0, 0.3])
            if t0 + 0.4 < sp < sh["end"]: cues.append(["riser", sp - 0.3, 0, 0.2, [1, 0], 1.2])
            if t0 + 0.05 < bm < sh["end"]: cues.append(["zap", bm, 0, 0.4])
        if T == "dots":  # a tick as each row starts lighting, a low hit when the ring circles the lit cells
            for k, r in enumerate(sh.get("rows", [])):
                at = r.get("at", sh["t"] + 0.15 + k * 0.4)
                cues.append(["tick", at + 0.2, 0, 0.22])
                if r.get("ring"): cues.append(["sub-hit", at + 0.2 + r.get("dur", 1.2), 0, 0.35])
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
        if len(c) > 5 and c[5]:  # trim to dur with a 0.25 s fade-out
            n_ = min(len(clip), int(c[5] * SR)); clip = clip[:n_].copy(); f_ = min(n_, int(0.25 * SR))
            clip[n_ - f_:] *= np.linspace(1, 0, f_, dtype=np.float32)[:, None]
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
