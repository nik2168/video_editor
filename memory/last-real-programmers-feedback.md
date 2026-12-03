---
name: last-real-programmers-feedback
description: 2026-11-01 user notes on the last-real-programmers style test - head-only bobblehead cut, no Tech Report intro, famous memes + famous-programmer cutouts + stock video are core
metadata:
  type: feedback
---
User notes on the style test (2026-11-01):
- Bobblehead head cut must be PRECISE: only the head (cut at the jaw/chin), not neck + shoulders.
- No Tech Report intro/ident in this video.
- Memes are the core of these videos: only the most famous ones, dense.
- Cutouts of FAMOUS programmers/tech people that make viewers laugh (reaction cutouts), not just the story's subjects.
- Stock videos where relevant, for retention.

**Why:** the first test read as evidence + 3D only; it lacked the meme/cutout energy that drives retention.
**How to apply:** for story/hybrid videos, plan a famous meme or famous-face cutout every 5-10 s and full-bleed stock b-roll, alongside evidence. Related: [[story-mode-meme-density]], [[last-real-programmers]], [[explainatory-motion-skill]].

**Head cut tool (2026-11-01):** kits/explainatory-motion/rig.py now cuts heads by default with MediaPipe's multiclass selfie segmenter (hair / face-skin / neck / clothes, model cached in ~/.cache/mediapipe). Run it with `uv run -q --no-project --python 3.11 --with mediapipe --with "opencv-python-headless<5" --with pillow`, because the project pins Python 3.11 and `--no-project` is required. Hats above the forehead stay on the head, and thin cables below mid-face are cleaned away. `--haar`/`--neck` give the old polygon cut. Old auto rigs are backed up in assets/img/rigs/_auto/. The hand-cut hand-off folder is input/last-real-programmers/cutouts/.
