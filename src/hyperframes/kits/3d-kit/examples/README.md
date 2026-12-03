# Hit-video examples (text only, reference)

Code and kit text of the best 3D Shorts, copied 2026-12-03 from `backup/` and `videos/` (gitignored) so cloud
sessions can read them. No models, textures, audio or renders: these won't run as they are. Read with
`.claude/skills/3d-kit-skill/PLAYBOOK.md`. To reuse something, move it into `../js` with options (kit rule);
never import from here.

Each folder: `project/` = HyperFrames source (`index.html`, `assets/*.js`, build scripts, CREDITS/HANDOVER),
`video/` = `script.txt`, `upload.txt`, `config/` (facts, CREDITS, mix scripts, cue lists).

| Video | Look at |
|---|---|
| time-freeze | `assets/beats.js` `simT` speed curve (slow-mo while one character keeps real time); `crash.js` instanced glass + sparks; `critters.js` bird/dragonfly POVs; `lineup.js` `pruneMorphs` (GPU OOM fix); `retarget.js` clip retargeting; `build/rb_to_glb.py` Rocketbox FBX → glb (still the converter) |
| giant-light-growth-trial | build script for re-cutting a finished MP4 (3D project was lost) |
| alkemade-fall | `cabin.js` `grab`, `chutePack`; `lanc.js` Lancaster; `main.js` `burn`, `burst`, `wisps`, `powder`, `spread` (fire, smoke, snow puffs); `shots.js` orbit-then-drop-past-lens hook |
| gimli-glider | `main.js` `fitModel` (scale/ground any glb), `stand` (rigs with feet below 0), height-fog ShaderChunk patch, `contrailMat`, `fanAngle`, `altitude` overlay, `landing` cameras, clipIntersection gear hiding |
| two-words | `main.js` `phonePose` / `thumbLocal` / `taps` (typing IK on a held phone), `orbit` + `fo` cameras, `mask` upper/lower clip blending; `video/config/mix.py` limiter buses (no loudnorm ducking) |
| ba5390-window | `main.js` `handAim`/`aim` (hands to grip points), `wrap`, `gasket`, `mkScrew`/`drive`/`mechanic` (real screws), `landing()` airfield cameras; `HANDOVER.md`; `video/config/scripts/prep_plane.py` (Blender: cut a window from a plane) |
