"""Write build/src/<id>.html for a cutaway-look section (story kit + kits/cutaway) from a shot list (JSON) - the HTML around the shots never changes.
usage: python3 build/section.py <id> <shots.json>      (the shot list lands inside <!--@SHOTS ... -->, see build/story.js)"""
import sys
from pathlib import Path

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
        .st.ca .mark {{ top: auto; bottom: 470px; left: 72px; }}
      </style>

      <div id="{sid}-root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-duration="@D@">
        <div class="st sm ca"><div class="bg"></div><div class="mark" data-layout-ignore>@codenik</div></div>
        <!--@AUDIO-->
      </div>

      <script>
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
