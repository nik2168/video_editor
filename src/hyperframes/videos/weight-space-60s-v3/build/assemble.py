"""Build compositions/*.html from build/src/*.html, then index.html (sections back to back + one music bed).

usage: python3 build/assemble.py [--words]      (--words: transcribe any section voice that has no words json yet)

Each source section may use these markers:
  /*@KIT_CSS*/  -> build/kit.css           /*@KIT_JS*/ -> build/kit.js
  /*@DATA*/     -> const D, VO, WORDS      (section length, voice start, whisper words)
  @D@           -> section length (attribute values)
  <!--@AUDIO--> -> the section's voice <audio> (+ its pre-mixed sfx stem when assets/sfx/<id>.wav exists)
Section length = pre + voice length + tail (build/sections.json).
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "build"
SECTIONS = json.loads((B / "sections.json").read_text())  # [{id, pre, tail}]
KIT_CSS = (B / "kit.css").read_text()
KIT_JS = (B / "kit.js").read_text()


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
    if True:
        audio = (f'<audio id="{sid}-vo" src="assets/voice/{sid}.wav" data-start="{s.get("pre", 0.4)}" data-duration="{vd:.3f}" '
                 f'data-track-index="10" data-volume="1" data-audio-group="voiceover"></audio>')
        sfx = ROOT / f"assets/sfx/{sid}.wav"
        if sfx.exists():
            audio += (f'\n        <audio id="{sid}-sfx" src="assets/sfx/{sid}.wav" data-start="0" data-duration="{min(dur(sfx), D):.3f}" '
                      f'data-track-index="12" data-volume="1" data-audio-group="sfx"></audio>')
        data = f"const D = {D}, VO = {s.get('pre', 0.4)};\n          const WORDS = {json.dumps(words, separators=(',', ':'))};"
        html = (src.read_text().replace("/*@KIT_CSS*/", KIT_CSS).replace("/*@KIT_JS*/", KIT_JS)
                .replace("/*@DATA*/", data).replace("@D@", str(D)).replace("<!--@AUDIO-->", audio))
        (ROOT / f"compositions/{sid}.html").write_text(html)
    hosts.append(f'''      <div id="el-{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
        data-start="{t:.3f}" data-duration="{D}" data-track-index="{1 + i % 2}" data-width="1080" data-height="1920"></div>''')
    rows.append({"id": sid, "start": round(t, 3), "duration": D, "voice": round(vd, 3), "built": src.exists()})
    t += D

total = round(t, 3)
only = [a for a in sys.argv[1:] if not a.startswith("--")]
(B / "sections.timeline.json").write_text(json.dumps(rows, indent=1))
FX_MUSIC = ('{"version":1,"nodes":[{"type":"lowshelf","id":"n0","label":"Warmth 90","params":{"frequency":90,"gain":3}},'
            '{"type":"peaking","id":"n1","label":"Voice room 160","params":{"frequency":160,"gain":-6,"q":1.7}},'
            '{"type":"peaking","id":"n2","label":"Voice room 400","params":{"frequency":400,"gain":-5,"q":1.7}},'
            '{"type":"peaking","id":"n3","label":"Voice presence 1600","params":{"frequency":1600,"gain":-8,"q":1.7}},'
            '{"type":"peaking","id":"n4","label":"Voice presence 2500","params":{"frequency":2500,"gain":-5,"q":1.7}}]}').replace('"', "&quot;")
music = ROOT / "assets/music/bed-full.wav"
music_el = (f'''      <!-- Music bed: "Voxel Revolution" by Kevin MacLeod (incompetech.com), CC BY 4.0; looped to length, static voice carve -->
      <audio id="music" src="assets/music/bed-full.wav" data-start="0" data-duration="{min(total, dur(music)):.3f}" data-track-index="9" data-volume="1.26" data-audio-group="music"
        data-fx-chain="{FX_MUSIC}"></audio>''' if music.exists() else "")

html = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0a0a0a; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #0a0a0a; }}
      [data-composition-id="main"] > div[data-composition-src] {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <!-- Weight-Space Programming Short (9:16, ref-style). Generated by build/assemble.py from build/sections.json + build/src/. -->
    <!-- Voice: Qwen3-TTS 1.7B clone of the ElevenLabs "Mark - casual, relaxed and light" reference (v3). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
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
