---
name: alkemade-short
description: 2026-11-25 Tropical Nik 9:16 Short on Nicholas Alkemade (18,000 ft fall, no parachute); plan approved, Kokoro am_michael voice, Charkhi world in morning light
metadata:
  type: project
---
Picked by the user from 4 jump stories (others: parachute stuck on plane tail 2025, D.B. Cooper, Luke Aikins; numbers in the plan). 50-60 s, 9:16. Plan: ~/.claude/plans/now-lets-plan-the-luminous-boot-of-*.md; files in videos/alkemade-fall/ (script, config/facts.md, Lancaster glbs), project src/hyperframes/videos/alkemade-fall.

User wants MORNING light though the real fall was near midnight: never state a time in the voice; description line says it happened at night. Corrected hook = "didn't break a single bone" (RAF Museum: burns, cuts, twisted knee), not "only hurt his leg".

**How to apply:** gates voice → 6 stills → 15 fps preview → final. Kit voice.py now takes VOICE=kokoro:am_michael. See [[3d-kit]], [[charkhi-dadri-short]], [[ai-voice-disclosure]].
**11-25:** voice approved (59.7 s, am_michael speed 1). 6 look stills in videos/alkemade-fall/iterations/stills-v1 AWAITING OK (times 2.5 10 25 35 39.5 58; wreck 58 is weakest). New kit modules: util, cloud2, cast (dir option), aviator.js (leather helmet/jacket shells over Rocketbox), forest.js (snow wood + bare grass, real fir3d.glb). Project: lanc.js, cabin.js, main.js (only the 6 shots, camera/animation rough).
**11-25 v2 look (user: refine graphics + animation + character against the Skydiver ref in ~/Downloads):** new character rig_airman.glb = CC BY "Russian pilot" clothes/harness/helmet skinned to Rocketbox skeleton + Rocketbox face (config/scripts/rig_airman.py; kit aviator.js `airman()`); kit land.js (winter farmland shader), fall() v2 (limbs lag the body turn, wind flutter, open fingers), low golden sun, cloud layers, orbiting hook camera. stills-v2 + motion-test-v1.mp4 AWAITING OK. Wreck now inside the burnt fuselage. GOTCHA: discard holes in a mesh still cast full shadows; sit() must reset rotation.x/z.
**11-25 preview v1 (1080p30, full 59.7 s, voice + captions + real SFX, -14 LUFS):** videos/alkemade-fall/iterations/preview-v1-1080p30.mp4 AWAITING WATCH. Render only 80 ms/frame (2.5 min). All shots in main.js SHOTS; mix = config/scripts/mix.py; words = config/scripts/words.py.
**11-26:** preview-v2 (hook now drops past the lens, real grab animation, exposure-lag fix in place(): kit stage.js sets grade after drawing = one frame late). Upload kit made (upload.txt, thumbnail.jpg "NO PARACHUTE"); 60 fps FINAL NOT rendered, weak-spot list open.
