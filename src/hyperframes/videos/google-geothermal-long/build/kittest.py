"""Kit test: one silent composition that shows every cutaway shot type, for snapshots before any voice exists.
usage: python3 build/kittest.py   -> compositions/kt.html + index.html (assemble.py overwrites index.html later)"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "build"
D = 31.0
SHOTS = [
    {"t": 0, "end": 6.5, "type": "xsec", "desert": True, "seed": 3,
     "objs": [{"art": "datacenter", "x": 1350, "w": 560}, {"art": "rig", "x": 620, "w": 170, "at": 0.6}],
     "bores": [{"id": "a", "x": 620, "to": 2.3, "w": 40, "at": 1.4, "dur": 3.2, "pod": "pill"}],
     "cam": [{"at": 0, "km": -0.2}, {"at": 1.6, "km": 1.2, "dur": 1.9}, {"at": 3.6, "km": 2.2, "dur": 1.5}],
     "gauge": {"max": 3, "temp": True, "at": 1.4, "keys": [{"at": 0, "d": 0, "temp": 15}, {"at": 1.4, "d": 2.3, "temp": 191, "dur": 3.2}]},
     "labs": [{"x": 760, "km": 1.72, "big": "2,300M", "small": "(7,700 FT)", "name": "Project Red", "sub": "Nevada, USA", "at": 4.6}],
     "brk": [{"x": 300, "from": 1.45, "to": 2.3, "text": "191°C", "sub": "(376°F)", "at": 5.0}],
     "fl": [{"side": "l", "at": 4.4}],
     "tags": [{"text": "GOOGLE", "cls": "callout md", "x": 1150, "y": 120, "rot": -3, "at": 0.4, "out": 1.5}]},
    {"t": 6.5, "end": 8.0, "type": "lava", "text": "The\nheat"},
    {"t": 8.0, "end": 11.5, "type": "planet", "r": 400, "cx": 760, "rays": {"at": 8.6, "n": 18},
     "stat": {"big": "47 TW", "small": "leaking out, all the time", "x": 1250, "y": 400, "at": 9.4},
     "cam": [{"at": 8.0, "z": 1.1}, {"at": 8.1, "z": 1.0, "dur": 3.2, "ease": "none"}]},
    {"t": 11.5, "end": 13.5, "type": "news", "bg": "assets/img/cape.jpg", "cat": "Energy",
     "head": "Google signs the <b>biggest geothermal deal</b> of its kind", "by": "Canary Media · Sept 2026", "at": 11.6},
    {"t": 13.5, "end": 16.0, "type": "blue", "prop": {"art": "datacenter", "w": 620, "at": 13.6}, "aim": True,
     "nums": [{"big": "24/7", "small": "never sleeps", "x": 150, "y": 160, "at": 14.3, "rot": -3}]},
    {"t": 16.0, "end": 18.0, "type": "cbars", "title": "How often it runs", "unit": "%",
     "items": [{"lab": "Geothermal", "v": 90, "hi": True}, {"lab": "Nuclear", "v": 92}, {"lab": "Wind", "v": 34}, {"lab": "Solar", "v": 24}],
     "src": "Source: U.S. EIA, capacity factors"},
    {"t": 18.0, "end": 21.0, "type": "xsec", "desert": True, "pxkm": 700,
     "bores": [{"id": "a", "x": 520, "to": 2.35, "turn": {"dir": 1, "len": 1.3, "r": 110}, "w": 34, "pod": "none"},
               {"id": "b", "x": 640, "to": 2.05, "turn": {"dir": 1, "len": 1.15, "r": 110}, "w": 34, "pod": "none"}],
     "cracks": {"a": "a", "b": "b", "n": 7, "at": 18.3},
     "flow": [{"bore": "a", "dir": "in", "at": 18.6, "c": "#4FC3FF"}, {"bore": "b", "dir": "out", "at": 19.0}],
     "xflow": {"a": "a", "b": "b", "at": 18.8},
     "glow": [{"x": 1000, "km": 2.2, "rx": 560, "ry": 170, "at": 18.2, "to": 0.8}],
     "cam": [{"at": 18.0, "km": 1.75, "x": 880, "z": 0.95}]},
    {"t": 21.0, "end": 23.0, "type": "paper", "wins": [{"img": "assets/img/cape.jpg", "x": 300, "y": 240, "w": 1320, "h": 620, "at": 21.1}],
     "pill": {"text": "Cape Station, Utah · Fervo Energy", "x": 340, "y": 830}},
    {"t": 23.0, "end": 27.0, "type": "loop", "boil": 23.7, "spin": 24.4, "boom": 25.1, "back": 25.7},
    {"t": 27.0, "end": 31.0, "type": "map", "hi": [{"iso": "ISL", "at": 27.6}, {"iso": "KEN", "at": 28.0}, {"iso": "USA", "at": 28.4}],
     "pins": [{"lon": 10.87, "lat": 43.24, "big": "1904", "name": "Larderello, Italy", "at": 27.3}, {"lon": -19.0, "lat": 64.9, "big": "~30%", "name": "Iceland", "at": 27.6},
              {"lon": 36.3, "lat": -0.9, "big": "~45%", "name": "Kenya", "at": 28.0, "dy": 10}, {"lon": -122.8, "lat": 38.8, "big": "1.5 GW", "name": "The Geysers", "at": 28.4}],
     "total": {"big": "16 GW", "small": "the whole world", "x": 90, "y": 760, "at": 29.4},
     "cam": [{"at": 27.0, "lon": 0, "lat": 30, "z": 1.0}, {"at": 29.8, "lon": -60, "lat": 35, "z": 1.3, "dur": 1.2}]},
]
src = (B / "section.py").read_text()
subprocess.run(["python3", str(B / "section.py"), "kt", "/dev/stdin"], input="[]", text=True, check=True, capture_output=True)
html = (B / "src/kt.html").read_text()
story = ROOT.parents[1] / "kits/story"
cut = ROOT.parents[1] / "kits/cutaway"
html = (html.replace("/*@STORY_CSS*/", (story / "story.css").read_text()).replace("/*@CUT_CSS*/", (cut / "cutaway.css").read_text())
        .replace("/*@STORY_JS*/", (story / "story.js").read_text()).replace("/*@CUT_JS*/", (cut / "cutaway.js").read_text() + "\nwindow.GEO_WORLD = " + (ROOT / "assets/img/world.json").read_text().strip() + ";")
        .replace("/*@SHOTS*/[]", json.dumps(SHOTS)).replace("/*@DATA*/", f"const D = {D}, VO = 0;\n          const WORDS = [];")
        .replace("@D@", str(D)).replace("<!--@AUDIO-->", ""))
(ROOT / "compositions/kt.html").write_text(html)
(B / "src/kt.html").unlink()
(ROOT / "index.html").write_text(f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #0a0a0a; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }} [data-composition-id="main"] > div[data-composition-src] {{ position: absolute; inset: 0; }}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1920" data-height="1080">
      <div id="el-kt" data-composition-id="kt" data-composition-src="compositions/kt.html" data-start="0" data-duration="{D}" data-track-index="1" data-width="1920" data-height="1080"></div>
    </div>
    <script>window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
  </body>
</html>
''')
print("wrote compositions/kt.html + index.html", D, "s")
