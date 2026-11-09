"""Write build/src/<id>.html for a cutaway-look section (story kit + kits/cutaway) from a shot list (JSON) - the HTML around the shots never changes.
usage: python3 build/section.py <id> <shots.json>      (the shot list lands inside <!--@SHOTS ... -->, see build/story.js)

v3 ships on Rushborn, so the accent is the Rushborn ice blue instead of the kit's default lime, and the
watermark is the Rushborn handle. ACCENT feeds both the stage's --accent (the CSS side) and
window.CUT_ACCENT (the SVG/tween side) so the two can never drift apart. COLD moves the cold-water
blue deeper, because the kit's default #4FC3FF reads as the same colour as an ice-blue accent.
"""
import sys
from pathlib import Path

ACCENT, COLD, MARK = "#1FD1FF", "#2C7EE1", "@itsrushborn"

sid, shots = sys.argv[1], Path(sys.argv[2]).read_text().strip()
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
        /*@CUT_CSS*/
      </style>

      <div id="{sid}-root" data-composition-id="{sid}" data-width="1920" data-height="1080" data-duration="@D@">
        <div class="st sm ca" style="--accent: {ACCENT}"><div class="bg"></div><div class="mark" data-layout-ignore>{MARK}</div></div>
        <!--@AUDIO-->
      </div>

      <script>
        window.CUT_ACCENT = "{ACCENT}"; window.CUT_COLD = "{COLD}";
        /*@STORY_JS*/
        /*@CUT_JS*/
        (function () {{
          /*@DATA*/
          const root = document.getElementById("{sid}-root");
          const tl = gsap.timeline({{ paused: true }});
          STORY(root, tl, D, WORDS, VO).run(/*@SHOTS*/[]);
          window.__timelines["{sid}"] = tl;
        }})();
      </script>
    </template>
  </body>
</html>
''')
print("wrote", sid)
