---
name: time-freeze-short
description: "2026-11-20 Tropical Nik 50 s Short: frozen Ferrari crash, girl shoves the boy clear in slow-mo, bird chase-cam 146 / dragonfly 300 FPS, she slaps the same boy; v3 (user-rewritten script) preview"
metadata:
  node_type: memory
  type: project
  originSessionId: 4a3840ab-9b80-4618-9dd8-bb2ed9b6de98
  modified: 2026-11-20T16:09:21.808Z
---

User idea (11-20). Plan: ~/.claude/plans/in-this-big-giant-polished-newell.md. Script v3 (user's text, proofread): input/time-freeze/script.txt (user original kept as script.v1-user.txt). Project src/hyperframes/videos/time-freeze, a NEW lean renderer (not giant-light's main.js).

Decisions: cat → bird (cats ~50 Hz see faster than us); the eagle model is on screen but the voice says pied flycatcher ~146 Hz (Boström 2016; no eagle data exists, user's call); dragonfly ~300 Hz (Healy/Galway 2022, preliminary); "crow" = crowd; never show the crash again after the rescue; girl pulls the boy clear.

Architecture: assets/fx.js = N shutter sub-frames (motion blur) → own scatter-gather DOF (depth texture) → accumulate → bloom → grade (split tone, CA, grain, freeze cool, barrel/hex POV). beats.js simT(t) = piecewise-linear RATE curve (freeze, resume, 0.4×, 0.2×, slap) integrated exactly; girlT runs real time through the freeze. lines.js = voice line times (peer timing-tf.py). park.js = Central Park edge avenue (PH CC0 trees LODs in assets/ph/lod, bench, lamp, hydrant, bin, asphalt/pavers) + Manhattan full-res 1.2 km SOUTH as hazed skyline. crash.js = keyed Ferrari/Figo + instanced glass/sparks/plastic/dust. cast.js = girl rb08 (girl-tf.glb Rocketbox clips), boy (Mixamo) driven by a hidden Rocketbox walker via retarget.js (direction retarget), crowd, traffic, bench man. critters.js + gag.js = bird / dragonfly / swat. shots.js = shots with lookOn/focusOn tracking, fn shots for POV. build/preview.sh <name> t0 t1 fps sub → output/time-freeze/<name>.mp4.

Gotchas: Ferrari glb faces -Z (ferYaw 0 = nose-first along +Z); Figo glb holds 2 cars, keep Object_4 only; Rocketbox bbox height fit fails on unposed skinned meshes → fit from head-to-toe bones; camera must read focus points AFTER posing the world; 9:16 hfov is narrow (fov 30 v ≈ 17° h), so track subjects; accumulation blend must write alpha 1 (else 1/n² dark); the Read tool caches by path, so use new sheet names.

Peer video-editor-bf (Sonnet) did models, PH, LODs, voice (Mark clone, ATEMPO 0.82, 44.08 s), captions; SFX parts 1+2 briefed. Next: user watches full-preview-v1, then the 60 fps final, thumbnail, kit.

**Why:** [[giant-light-short]] lineage; [[shorts-hooks-no-music]], [[shorts-safe-zone]], [[rushborn-3d-short-look]], [[delegation-by-model]].
**How to apply:** iterate with `Q="sub=1" sh build/sheet.sh <newname> t...`; final render via hyperframes (60 fps, sub 8).

v3 (11-20, user rewrote script.txt with bracket notes; spoken lines in input/time-freeze/script.voice.txt, only 2 typo fixes): line 2-3 = ONE frozen drone take (shots.js `take:` keys, Catmull-Rom + Hermite holds, `via` keys don't stop); girl stands shocked on the crosswalk, walks (stride-matched), shoves the boy ahead in slow-mo (girl clock 0.45x, beats.js T.grab/T.safe), no walking back; n6-n8 = one fn take bird face -> chase cam above/behind (bright grade `bright`, SUNB) -> dragonfly chase; gag = the RESCUED boy standing by the bench (bench man removed). Gotchas: Rocketbox girl clips carry pelvis forward travel that snaps back each loop (the "glitch") -> stripped in girl.js, girl.speed = m/s per clip; bird + dragonfly models face +X (fwdFix -PI/2); mixamo Head bone is at the skull base (cheek = head + (-0.115, 0.05, 0.045) facing -X); n5 pause 2.0 s in timing-tf.py.

**11-21 thumbnail DOF (user: more depth of field, subjects crisp):** new still-only knobs in main.js/fx.js (video defaults unchanged): `dofsharp=m` (everything nearer than m stays sharp, blur ramps behind = portrait mode), `dofamt`, `dofmax`, `doftaps` (72 video; 600 for stills, else bokeh looks grainy). Used: `PNG=1 node build/grab.cjs <out> "thumb&sub=8&dofsharp=14.5&dofamt=44&dofmax=60&doftaps=600" 1.75` + ffmpeg unsharp/vignette(PI/7)/eq → output/time-freeze/thumbnail-1-dof.jpg. At t=1.75 boy 4.9 m, Ferrari 9 m, red car ~13 m.
