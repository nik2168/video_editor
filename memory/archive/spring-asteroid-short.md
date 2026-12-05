---
name: spring-asteroid-short
description: "2026-11-10 Rushborn Zack-D Short \"giant springs vs asteroid\": v1 28.8 s (YT private, FB+IG live); v2 52.3 s Zack-D narration rendered, awaiting listen; space-scene kit + gotchas"
metadata:
  type: project
---

Project `src/hyperframes/videos/spring-asteroid`, final `output/spring-asteroid/spring-asteroid.mp4` (28.8 s, −14.3 LUFS),
voice-only cut, SFX stem, one thumbnail, upload kit. User's own script lightly refined (input/spring-asteroid/script.txt);
user kept their ending ("spring hits the Earth exactly as hard", wrecks Earth and Moon) and asked for the fact as
"% of iron in Earth's crust" (>50 %). Mark clone via build/voice.py. v1 IS uploaded: YouTube QoJ5GeszzyY private, Facebook + Instagram reels live (output/spring-asteroid/*.json).

**v2 (same day):** user said v1 "very short", wanted 50-60 s, natural. Rejected my first rewrite (hype lines, "boing") and the v1
wording: wants Zack-D / feather-melon narration = "If you..., could you...", "Let's say...", "would" chain, "So far, so good.
But there's a problem.", "Meanwhile,...". Approved script in input/spring-asteroid/script.txt (v1 in script-v1.txt).
Mark is fast (47 s raw): ATEMPO 0.96 + wider GAPS gave 50.9 s voice → 52.3 s video; build/timing.py now divides by ATEMPO.
New shots: approach from deep space, Everest flat cut-out (makeMountain in props.js, depthTest off) + "10 km" + 20 km/s count,
build-it orbit, slow squeeze, desaturated "problem" beat, arrows + "=" tag (#tag projects a 3D point; Inter, Kanit is italic-only),
chase shot to the Moon with "5 HOURS", Moon close hit, both-wrecked wide. Output spring-asteroid-v2.mp4 (-14.0 LUFS), v2 kit
spring-asteroid-v2.upload.txt; v1 scene kept as assets/scene-v1.js, v1 voice in assets/voice/v1/.
Gotcha: a new shot branch must sit before any older `q < X` branch that would swallow it (the v1 tiny-impact branch hid the approach shot).

**Look the user asked for (zackdfilms screenshot):** realistic Earth on a star field, flat orange 3D arrows, big coloured
number on top with a tick line, white caption low, whip-pan cuts. Reusable pieces: `assets/planet.js` (one planet shader
for Earth + Moon with cap / shock-front / crack overlays, clouds, atmosphere shell, NASA star map + crisp points),
`assets/props.js` (compressible helix spring, instanced spring ring, flat arrow, debris burst), whip() + directional
blur in the grade pass in scene.js.

**Asset sources that worked:** svs.gsfc.nasa.gov (CGI Moon Kit tif, starmap exr → convert with sips/ffmpeg; keep stars
as 8-bit PNG, JPEG blocks show once boosted), Commons `Special:FilePath/<name>` for Blue Marble 24k and Solar System
Scope clouds (CC BY 4.0, credit needed) and PD explosion oggs. eoimages.gsfc.nasa.gov timed out.

**Gotchas:** mergeGeometries needs matching attributes (delete uv on CylinderGeometry); no wake/glow on the asteroid,
an additive trail card read as a hard orange beam and space has no air anyway; three SphereGeometry puts lon 0 at +X and
the Americas at +Z; sfx library is only 54 sounds (no boom/rumble/metal) so explosions came from Commons and metal hits
from armor-bullets' BigSoundBank files; real-sfx scripts need `.venv/bin/python` (no bare `python`).

Related: [[feather-melon-v2-short]], [[armor-bullets-short]], [[rushborn-channel]], [[shorts-safe-zone]], [[ai-voice-disclosure]], [[ref-script-flow]]
