"""Write build/src/<id>.html for a story-look section from a shot list (JSON) - the HTML around the shots never changes.
usage: python3 build/section.py <id> <shots.json>      (the shot list lands inside <!--@SHOTS ... -->, see build/story.js)"""
import json, sys
from pathlib import Path

sid, shots = sys.argv[1], Path(sys.argv[2]).read_text().strip()
# v3 (2026-11-03): "chip": [n, of, at] in sections.json = a TYPE n/of progress pill bottom-left from `at` s (retention cue: how much is left)
row = next((s for s in json.loads((Path(__file__).parent / "sections.json").read_text()) if s["id"] == sid), {})
chip = js = ""
if row.get("chip"):
    n, of, at = row["chip"]
    dots = "".join(f'<i class="{"on" if k < n else ""}"></i>' for k in range(of))
    chip = (f'<div class="tchip" data-layout-ignore style="position:absolute;left:40px;bottom:34px;z-index:45;opacity:0;display:flex;align-items:center;gap:14px;'
            f'padding:10px 20px 8px;border-radius:999px;background:rgba(15,13,14,.88);border:1px solid rgba(247,241,215,.18);'
            f'font:400 40px/1 \'Lilita One\',sans-serif;color:#F7F1D7;letter-spacing:.02em">TYPE <b style="color:#F7C12D;font-weight:400">{n}</b>/{of}'
            f'<span style="display:flex;gap:7px">{dots}</span></div>'
            '<style>.tchip i{width:16px;height:16px;border-radius:50%;background:rgba(247,241,215,.22);display:block}.tchip i.on{background:#F7C12D}</style>')
    js = f'tl.fromTo(root.querySelector(".tchip"), {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power3.out", immediateRender: false }}, {at});'
(Path(__file__).parent / f"src/{sid}.html").write_text(f'''<!DOCTYPE html>
<html>
  <head><meta charset="UTF-8"></head>
  <body>
    <!--@SHOTS
{shots}
    -->
    <template>
      <style>
        /*@STORY_CSS*/
      </style>

      <div id="{sid}-root" data-composition-id="{sid}" data-width="1920" data-height="1080" data-duration="@D@">
        <div class="st sm"><div class="bg"></div><div class="mark" data-layout-ignore>@codenik</div>{chip}</div>
        <!--@AUDIO-->
      </div>

      <script>
        /*@STORY_JS*/
        (function () {{
          /*@DATA*/
          const root = document.getElementById("{sid}-root");
          const tl = gsap.timeline({{ paused: true }});
          STORY(root, tl, D, WORDS, VO).run(/*@SHOTS*/[]);
          {js}
          window.__timelines["{sid}"] = tl;
        }})();
      </script>
    </template>
  </body>
</html>
''')
print("wrote", sid)
