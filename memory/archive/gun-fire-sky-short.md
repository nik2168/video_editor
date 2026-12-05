---
name: gun-fire-sky-short
description: "2026-11-11 Rushborn Zack-D Short \"fire a gun into the sky, can it kill?\" 43.6 s, polyfork low-poly winter world, Mark voice; rendered, not uploaded; polyfork API + rig/IK + sourcing gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: 59e11829-4b1a-40b4-87ec-1b660eccb53b
  modified: 2026-11-11T15:36:22.139Z
---

User's own idea + ref in input/gun_fire_shorts/ (ref_script.txt, ref_models from polyfork). User rejected a New Year's line and a "doctors studied 118 people" line (can't show doctors); ending = "30% chance it's your last walk" (Ordog 1994 J Trauma, 32% died). Script approved in input/gun_fire_shorts/script.txt (146 words → 42.95 s Mark voice).

Project `src/hyperframes/videos/gun-fire-sky` (assets/world.js winter world, chars.js polyfork rig + 2-bone IK, scene.js shots, build/grab.cjs fast stills via local http server, build/sfx/cues.json). Output `output/gun-fire-sky/gun-fire-sky.mp4` + sfx stem + thumb-0.5.jpg + upload kit. Not uploaded.

**polyfork.dev** (free, commercial licence): public JSON API, no auth — `/api/assets?q=&free=1`, GLB at `/cdn/<id>.glb`. Characters "-base" ids are skinned with Idle/Walk/Run, T-pose bind with identity bone rotations, face +Z, arms along ±X (so aimBone/ik2 is trivial). shopper-base = trench-coat man (hide `attach-` meshes = bags). Models are vertex-coloured, no textures.

**Gotchas:** portrait frame is only ~11 m wide at 30 m (roadside trees "missing"); an unpositioned 900 m moon sprite at the origin washed the whole scene light blue; fog/snow must change continuously with camera altitude (a 60 m threshold made a visible jump); an edge-on trajectory reads as a vertical line, so use an oblique camera + dots; Wikimedia Commons rate-limits/truncates larger downloads (wind bed never came through, check sizes vs content-length); BigSoundBank search is JS-only now. real-sfx: role levelling capped hierarchy at 7.7, so `--no-level-roles` gave 10.

**v2 (2026-11-11, same day):** daylight recut per [[rushborn-3d-short-look]]: `output/gun-fire-sky/gun-fire-sky-v2.mp4` (43.6 s, -14.6 LUFS) + `-v2-sfx.wav`, thumbs `thumb-v2-*.jpg`, kit updated. Script v2 (present-tense hook, "220 km/h to kill someone"; description keeps the skin-breaking wording). One continuous shooter performance (bolt, raise, fire, recoil), white SVG speedometer `#dial`, 1-2 word captions (build/captions.py MAXW=2). v1 sources kept in `build/v1/`. Still no wind bed (Commons truncated again) and the gunshot is still the pistol recording. Awaiting the user's watch; not uploaded.

Related: [[feather-melon-v2-short]], [[spring-asteroid-short]], [[armor-bullets-short]], [[rushborn-channel]], [[ai-voice-disclosure]], [[shorts-safe-zone]]

**v3 (2026-11-11):** fix pass → `output/gun-fire-sky/gun-fire-sky-v3.mp4` (picture re-render + v2 audio stream-copied); v2 sources in `build/v2/`. Fixes: frame-0 arms-out bug (group.matrixWorld identity on first at() → `updateMatrixWorld` in poseShooter), apex/down vertical whips removed + `arcLerp` camera blends (steady bullet 15–19 s), dial 360 px at top 140 and hidden in the girl close-up, captions 66 px with per-shot `--capTop` (tilt shot 560), thin-lens bokeh (`uThin`, aperture 0.014) on girl/walk shots. Awaiting watch, not uploaded.
v3 thumb: `output/gun-fire-sky/thumb-v3-19.3.jpg` = `PNG=1 node build/grab.cjs <dir> "thumb&girl&noarrow&v=330&gy=-0.1&gd=3.5" 19.3` (thumb-only girl placed in camera space below the falling bullet, dial forced to 330, no DOF/blur) + ffmpeg eq/unsharp.
Playground: Uploads tab reads only `output/<slug>/<slug>.mp4` + `thumbnail*.png|jpg`; so gun-fire-sky.mp4 = v3 copy, v1 renamed gun-fire-sky-v1.mp4, thumbnail-v3.jpg added, kit has 5 titles.
11-11: first playground upload 0dVjaOIDIBk went to the wrong channel and was deleted (on neither channel now); record archived as output/gun-fire-sky/youtube.deleted-0dVjaOIDIBk.json. FB + IG reels are live. Still needs a YouTube upload on Rushborn.
