---
name: jupiter-moons-short
description: "2026-11-23 Tropical Nik 3D Short: Earth with 115 moons -> Jupiter; script v1 + facts saved, FINAL rendered + kit + thumbnail, not uploaded"
metadata:
  type: project
---
User's outline (11-23): hook "imagine Earth had 105 moons" (girl + crowd) -> Jupiter -> moves the Sun -> shrinking red storm -> protects us from asteroids -> other NASA facts. I changed 105 to 115 (NASA), never "most moons" (Saturn 293), and made the shield two-sided (Lexell 1770). Files: videos/jupiter-moons/{script.txt,script.voice.txt,config/facts.md}. Plan approved as rough script; next = user edits, then Mark one-take voice, fork of [[black-hole-removed-short]].

**Why:** user drafts outline, I research, they edit before any voice or build.
**How to apply:** [[edit-only-what-asked]], [[voice-single-take]], [[real-proof-for-explanations]].

**11-23 v3:** user edits in script.voice.txt (not script.txt; check BOTH after an edit). Voice = nikhils-personal-voice (user ask), one take seed 7, 80.48 s, 3.7 words/s, complete (a plain-text Whisper pass dropped 18 s; a timestamped `-ml 60` pass showed it all). New scene: girl shrinks and falls into Jupiter's gas on "no one can even land"; real NASA evidence throughout. Flagged, awaiting user: "surface ... poisonous gases and liquid metal" (no real surface), "sixty visible twenty four hours". Own voice = no AI-voice disclosure paragraph needed.

**11-23 preview v1:** both lines swapped, voice v2 85.68 s (no atempo). Project src/hyperframes/videos/jupiter-moons: jup.js (objects + raymarched fallScene), shots.js (stage/SEG/girlAt/camAt), proof.js cards (11 real images + 3 NASA page captures), beats.js. Preview videos/jupiter-moons/iterations/preview-v1-15fps.mp4 (1294 frames), AWAITING WATCH. Gotchas: preview.sh used to mask a crash as a half-length video (now checks the frame count); inverse-projection rays use z=-1 (far 1e7 breaks); point light must be reset per segment (seek-safety); Wikimedia: only listed thumb sizes 1280/1920/3840. Wind claim: NASA text >400 mph vs Hubble map scale ~430 km/h, flagged.

**11-23 preview v2 (user notes on v1):** page screenshots ONLY where proof is needed (removed at 0:11 + Hubble disk); Jupiter + 115 moons with orbit rings; Sun/Jupiter from the side, slightly above; girl never stands with straight arms (gesture/pointing/lean on every beat, living sway); shrink + fall = ONE camera shot (fallScene shader: analytic Jupiter grows 2.4→72 → clouds; girl constant; no cards inside, so Juno clouds + Galileo probe cards dropped); moonlit park (glow halos, 3 cool lights, shaded lawn); opening = one crane move. 0:42 blink = pow(negative) NaN in Jupiter shader → bloom black frames; clamp every pow base. Check every preview with the YAVG reversal detector (signalstats). iterations/preview-v2-30fps.mp4 awaiting watch.

**11-23 FINAL:** videos/jupiter-moons/jupiter-moons.mp4 1080x1920 60 fps 86.3 s, -14 LUFS, + thumbnail.jpg (0:11 plate, LIFE ON JUPITER, red arrow to Europa, user ask) + upload.txt. Not uploaded. Motion-blur sub-frames must be clamped inside the shot (shots.js inShot), else the frame before a cut flashes.
