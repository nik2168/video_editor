"""Build compositions/*.html from build/src/*.html, then index.html (sections back to back + one music bed).

usage: python3 build/assemble.py [--words]      (--words: transcribe any section voice that has no words json yet)

Each source section may use these markers:
  /*@STORY_CSS*/ /*@STORY_JS*/ -> src/hyperframes/kits/story/story.css / story.js (the shared story renderer)
  /*@CUT_CSS*/ /*@CUT_JS*/     -> src/hyperframes/kits/cutaway/cutaway.css / cutaway.js (extra shot types: xsec planet lava blue news paper cbars)
  /*@DATA*/     -> const D, VO, WORDS      (section length, voice start, whisper words)
  /*@FILE:p*/[] -> the JSON file at p (e.g. a real terminal capture from build/ansi.py)
  @D@           -> section length (attribute values)
  <!--@AUDIO--> -> the section's voice <audio> (+ its pre-mixed sfx stem when assets/sfx/<id>.wav exists)
Section length = pre + voice length + tail (build/sections.json).
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "build"
SECTIONS = json.loads((B / "sections.json").read_text())  # [{id, pre, tail}]
KIT = ROOT.parents[1] / "kits/story"  # shared story renderer (story mode = stage class "sm")
STORY_CSS = (KIT / "story.css").read_text()
STORY_JS = (KIT / "story.js").read_text()
CUT = ROOT.parents[1] / "kits/cutaway"  # flat-2D cutaway look (Cleo Abram ref), registered into STORY via window.STORY_EXT
CUT_CSS, CUT_JS = (CUT / "cutaway.css").read_text(), (CUT / "cutaway.js").read_text()
# Generic words ident (compositions/ident.html, hand-written) spliced in after the cold open, with its
# own 6.4 s beat. No channel name, so it carries over to any news / motion-graphics video.
IDENT, IDENT_AFTER, IDENT_D = "compositions/ident.html", "s1-cold-open", 6.4
_NORM = lambda w: re.sub(r"\.$", "", re.sub(r"[^a-z0-9.']", "", str(w).lower().replace("’", "'")))
# the same word heard differently by whisper for different voices: cue phrases match either spelling
# v3 (Qwen/Mark voice): whisper runs "The catch is that" together as "The catches that"
EQUIV = {"furvo": "fervo", "furvo's": "fervo's", "5": "five", "10": "ten", "longterm": "long",
         "superpowered": "superpower", "catches": "catch", "units": "unit", "1": "one"}
NORM = lambda w: EQUIV.get(_NORM(w), _NORM(w))


def shots_for(sid: str, src_text: str, words: list, vo: float, D: float):
    """<!--@SHOTS [[cue, type, {opts}], ...] --> -> resolved shot dicts (local seconds). A cue is a spoken phrase found after the
    previous shot ("^phrase" = its end, "phrase|+0.2" = offset, "phrase#2" = 2nd hit after), or a number. Nested "at" fields resolve
    the same way after their shot's start. Written to build/shots/<id>.json for sfx.py."""
    m = re.search(r"<!--@SHOTS(.*?)-->", src_text, re.S)
    if not m:
        return None
    toks = [(w["start"] + vo, w["end"] + vo, NORM(w["text"])) for w in words]

    def res(spec, after):
        if isinstance(spec, (int, float)):
            return after + spec
        off = 0.0
        if "|" in spec:
            spec, o = spec.split("|"); off = float(o)
        end = spec.startswith("^"); spec = spec.lstrip("^")
        nth = 1
        if "#" in spec:
            spec, n = spec.split("#"); nth = int(n)
        q = [NORM(x) for x in spec.split()]
        hits = 0
        for i in range(len(toks)):
            if toks[i][0] < after - 0.001:
                continue
            if all(i + k < len(toks) and toks[i + k][2] == x for k, x in enumerate(q)):
                hits += 1
                if hits == nth:
                    return round((toks[i + len(q) - 1][1] if end else toks[i][0]) + off, 3)
        raise SystemExit(f"{sid}: cue not found {spec!r} after {after:.2f}")

    def deep(o, after):
        if isinstance(o, dict):
            return {k: (res(v, after) if k in ("at", "labAt", "punch", "until", "out", "boil", "spin", "boom", "back", "hlAt") and v is not None else deep(v, after)) for k, v in o.items()}
        if isinstance(o, list):
            return [deep(x, after) for x in o]
        return o

    out, prev = [], 0.0
    for i, row in enumerate(json.loads(m.group(1))):
        cue, typ, opts = row[0], row[1], (row[2] if len(row) > 2 else {})
        t = 0.0 if i == 0 else max(prev + 0.05, res(cue, prev + 0.01) - 0.06)
        sh = deep(opts, t - 0.05)
        if sh.get("bh"):  # a rig that isn't made yet is skipped with a warning, not a crash
            miss = [g["rig"] for g in sh["bh"] if not (ROOT / f"assets/img/rigs/{g['rig']}/rig.json").exists()]
            if miss: print(f"  WARN {sid}: bobblehead rig missing, skipped: {', '.join(miss)}")
            sh["bh"] = [g for g in sh["bh"] if g["rig"] not in miss]
        for g in sh.get("bh", []):  # bobblehead extra (kits/story bh): inline the rig metrics
            g["dir"] = f"assets/img/rigs/{g['rig']}"
            g["R"] = json.loads((ROOT / g["dir"] / "rig.json").read_text())
        sh.update(t=round(t, 3), type=typ)
        out.append(sh); prev = t
    for a, b in zip(out, out[1:] + [None]):
        a["end"] = b["t"] if b else D
    (B / "shots").mkdir(exist_ok=True)
    (B / f"shots/{sid}.json").write_text(json.dumps(out, indent=1))
    return out


def ar(p: Path) -> float:
    w, h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(p)],
                          capture_output=True, text=True).stdout.strip().split(",")
    return round(int(w) / int(h), 4)


def dur(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def words_for(sid: str) -> list:
    wj = ROOT / f"assets/voice/{sid}-words.json"
    if not wj.exists() and "--words" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(ROOT / f"assets/voice/{sid}.wav", Path(tmp) / "vo.wav")
            subprocess.run(["npx", "--yes", "hyperframes@0.8.120", "transcribe", "vo.wav", "-d", ".", "--json"],
                           cwd=tmp, capture_output=True, text=True)
            raw = json.loads((Path(tmp) / "transcript.json").read_text())
        wj.write_text(json.dumps([{"text": w["text"], "start": w["start"], "end": w["end"]} for w in raw], indent=0))
        print(f"  transcribed {sid}: {' '.join(w['text'] for w in raw)}")
    return json.loads(wj.read_text()) if wj.exists() else []


def snap(x: float) -> float:
    return round(round(x * 30) / 30, 3)  # whole frames at 30 fps


only = [a for a in sys.argv[1:] if not a.startswith("--")]  # rebuild only these compositions (the timeline still covers all)
t, hosts, rows = 0.0, [], []
for i, s in enumerate(SECTIONS):
    sid = s["id"]
    vo = ROOT / f"assets/voice/{sid}.wav"
    src = B / f"src/{sid}.html"
    if not vo.exists() or not src.exists():  # not built yet: leave it out of index.html
        rows.append({"id": sid, "start": None, "duration": None, "voice": round(dur(vo), 3) if vo.exists() else None, "built": False})
        continue
    vd = dur(vo)
    D = snap(s.get("pre", 0.4) + vd + s.get("tail", 0.6))
    words = words_for(sid)
    if not only or sid in only:
        audio = (f'<audio id="{sid}-vo" src="assets/voice/{sid}.wav" data-start="{s.get("pre", 0.4)}" data-duration="{vd:.3f}" '
                 f'data-track-index="10" data-volume="1" data-audio-group="voiceover"></audio>')
        sfx = ROOT / f"assets/sfx/{sid}.wav"
        if sfx.exists():
            audio += (f'\n        <audio id="{sid}-sfx" src="assets/sfx/{sid}.wav" data-start="0" data-duration="{min(dur(sfx), D):.3f}" '
                      f'data-track-index="12" data-volume="1" data-audio-group="sfx"></audio>')
        data = f"const D = {D}, VO = {s.get('pre', 0.4)};\n          const WORDS = {json.dumps(words, separators=(',', ':'))};"
        st = shots_for(sid, src.read_text(), words, s.get("pre", 0.4), D)
        evs = sorted({x["img"] for x in (st or []) if x["type"] == "ev"} | {y["img"] for x in (st or []) if x["type"] == "evs" for y in x["items"]})
        if any(x["type"] == "map" for x in (st or [])):  # the flat world map's country paths (assets/img/world.json, Natural Earth 110m)
            evmeta_geo = "window.GEO_WORLD = window.GEO_WORLD || " + (ROOT / "assets/img/world.json").read_text().strip() + ";"
        else:
            evmeta_geo = ""
        evmeta = evmeta_geo + "window.EVMETA = Object.assign(window.EVMETA || {}, {" + ",".join(
            f'"{e}":' + (ROOT / f"assets/img/{e}.json").read_text().strip() for e in evs) + "});"
        for x in (st or []):  # b-roll that isn't fetched yet: warn and leave the shot without it
            if x.get("bv") and not (ROOT / f"assets/broll/{x['bv']}.mp4").exists():
                print(f"  WARN {sid}: b-roll missing, skipped: {x['bv']}.mp4"); x.pop("bv")
        bvs = "".join(f'<video id="{sid}-bv{i}" class="clip bv" data-shot="{i}" src="assets/broll/{x["bv"]}.mp4" muted playsinline data-start="{x["t"]}" '
                      f'data-duration="{min(x["end"] - x["t"], 9.8):.3f}" data-track-index="{20 + i % 2}"></video>' for i, x in enumerate(st or []) if x.get("bv"))
        # em: true = this shot shows the section's explainatory-motion 3D render (assets/em/<sid>.mp4, same voice clock)
        bvs += "".join(f'<video id="{sid}-em{i}" class="clip bv" data-shot="{i}" src="assets/em/{sid}.mp4" muted playsinline data-start="{x["t"]}" '
                       f'data-media-start="{max(0, x["t"] - s.get("pre", 0.4)):.3f}" data-duration="{x["end"] - x["t"]:.3f}" data-track-index="{22 + i % 2}"></video>'
                       for i, x in enumerate(st or []) if x.get("em"))
        def gv_tag(i, x, g):  # meme clip (kits/story "gv"); on an "mm" shot it stays up for the whole shot
            clip, at = ROOT / f"assets/gif/{g['src']}.mp4", g.get("at", x["t"])
            if not clip.exists():
                print(f"  WARN {sid}: meme clip missing, skipped: {clip.name}"); return ""
            d = x["end"] - at if x["type"] == "mm" else min(g.get("dur", 3), x["end"] - at)
            return (f'<video id="{sid}-gv{i}" class="clip gv" data-shot="{i}" src="assets/gif/{g["src"]}.mp4" muted playsinline data-start="{at:.3f}" '
                    f'data-duration="{min(d, dur(clip) - 0.05):.3f}" data-ar="{ar(clip)}" data-track-index="{22 + i % 2}"></video>')
        gvs = "".join(gv_tag(i, x, x["gv"]) for i, x in enumerate(st or []) if x.get("gv"))
        def qc_tag(i, x):  # quote clip: the subject's own words WITH audio (the voice leaves a hole for it, build/voice.py)
            d = min(dur(ROOT / f"assets/clips/{x['clip']}.mp4"), x["end"] - x["t"])
            return (f'<video id="{sid}-qc{i}" class="clip qc" data-shot="{i}" src="assets/clips/{x["clip"]}.mp4" playsinline data-has-audio="true" '
                    f'data-start="{x["t"]:.3f}" data-duration="{d:.3f}" data-volume="1" data-track-index="24"></video>')
        gvs += "".join(qc_tag(i, x) for i, x in enumerate(st or []) if x["type"] == "qc")
        html = (src.read_text().replace('<div class="bg"></div>', '<div class="bg"></div>' + bvs + gvs).replace("/*@STORY_CSS*/", STORY_CSS).replace("/*@CUT_CSS*/", CUT_CSS).replace("/*@CUT_JS*/", CUT_JS).replace("/*@STORY_JS*/", STORY_JS + "\n" + evmeta)
                .replace("/*@SHOTS*/[]", json.dumps(st or []))
                .replace("/*@DATA*/", data).replace("@D@", str(D)).replace("<!--@AUDIO-->", audio))
        html = re.sub(r"/\*@FILE:([^*]+)\*/\[\]", lambda m: (ROOT / m.group(1)).read_text().strip(), html)  # inline a JSON asset
        (ROOT / f"compositions/{sid}.html").write_text(html)
    hosts.append(f'''      <div id="el-{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
        data-start="{t:.3f}" data-duration="{D}" data-track-index="{1 + i % 2}" data-width="1920" data-height="1080"></div>''')
    rows.append({"id": sid, "start": round(t, 3), "duration": D, "voice": round(vd, 3), "built": src.exists()})
    t += D
    if sid == IDENT_AFTER and (ROOT / IDENT).exists():
        hosts.append(f'''      <div id="el-ident" data-composition-id="ident" data-composition-src="{IDENT}"
        data-start="{t:.3f}" data-duration="{IDENT_D}" data-track-index="3" data-width="1920" data-height="1080"></div>
      <audio id="ident-beat" src="assets/ident/beat.wav" data-start="{t:.3f}" data-duration="{IDENT_D}" data-track-index="8" data-volume="1" data-audio-group="sfx"></audio>''')
        rows.append({"id": "ident", "start": round(t, 3), "duration": IDENT_D, "voice": None, "built": True})
        t += IDENT_D

total = round(t, 3)
(B / "sections.timeline.json").write_text(json.dumps(rows, indent=1))
FX_MUSIC = ('{"version":1,"nodes":[{"type":"lowshelf","id":"n0","label":"Warmth 90","params":{"frequency":90,"gain":3}},'
            '{"type":"peaking","id":"n1","label":"Voice room 160","params":{"frequency":160,"gain":-6,"q":1.7}},'
            '{"type":"peaking","id":"n2","label":"Voice room 400","params":{"frequency":400,"gain":-5,"q":1.7}},'
            '{"type":"peaking","id":"n3","label":"Voice presence 1600","params":{"frequency":1600,"gain":-8,"q":1.7}},'
            '{"type":"peaking","id":"n4","label":"Voice presence 2500","params":{"frequency":2500,"gain":-5,"q":1.7}}]}').replace('"', "&quot;")
music = ROOT / "assets/music/bed-full.wav"
music_el = (f'''      <!-- Music bed (build/music.py): "Impact Andante", Kevin MacLeod, CC BY 4.0; static voice carve -->
      <audio id="music" src="assets/music/bed-full.wav" data-start="0" data-duration="{min(total, dur(music)):.3f}" data-track-index="9" data-volume="1.26" data-audio-group="music"
        data-fx-chain="{FX_MUSIC}"></audio>''' if music.exists() else "")  # ponytail: no bed in this video; a bed would also play under the intro

html = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0a0a0a; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #0a0a0a; }}
      [data-composition-id="main"] > div[data-composition-src] {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <!-- Google geothermal long-form (16:9, CODE; intro after the cold open). Generated by build/assemble.py from build/sections.json + build/src/. -->
    <!-- Voice: Qwen3-TTS 1.7B clone of src/assets/voices/mark-el-6s (v3, Rushborn cut; no channel ident). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}

{music_el}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
(ROOT / "index.html").write_text(html)
print("total", total)
for r in rows:
    print(f"  {r['id']:<20} {r['start'] if r['start'] is not None else '-':>8}  +{r['duration'] or '-':<7} voice {r['voice'] or '-':>6}  {'built' if r['built'] else '-'}")
