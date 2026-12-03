---
name: 3d-kit-skill
description: Make a 3D physics/space/story video (Tropical Nik, Cosmic Nik) in Three.js from the shared 3d-kit - 9:16 Shorts or 16:9 film. Use for "3D short", "3D video", "next 3d reel", "like giant light / black hole / jupiter / time freeze / charkhi dadri", or a fix or re-render of one.
---
# 3D video, fast path

Kit: `src/hyperframes/kits/3d-kit` (K below). Read `K/js/stage.js` and the template first; they are short. Never copy code from an older video: if a world/prop/effect there is worth reusing, move it into `K/js` with options and link it. Never edit a kit file to suit one video; add an option with the old behaviour as default.

## Order (do not skip a gate)
1. **Script** saved to `videos/<slug>/script.txt` (user's wording; grammar + marked facts only) + facts. User approves.
2. **Assets** while they review: read `PLAYBOOK.md` (this folder) first. Real downloaded models for every hero object, character, vehicle and set; never hand-model them in Three.js. Write one list, `python3 -I K/fetch.py <dir> list.txt`, licences to `config/CREDITS.md`. List what the kit already has; default to an existing world (park, street, space). A new world needs the user's yes.
3. **Voice** one take: `sh K/heavy.sh .venv/bin/python K/voice.py <slug>`. **User approves before any visual work.** Then word times -> `assets/beats.js`.
4. **Project**: `sh K/new.sh <slug>`, set `data-duration`, build.
5. **Look gate**: about 6 hero stills, one per location (`node K/grab.cjs <project> <dir> "" t1 t2 ...`). Stop and show them. Nothing else is built until OK.
6. **Camera pass**: rough preview with voice, framing and timing only.
7. **Preview**: `node K/smoke.cjs <project>` must pass, then `sh K/heavy.sh node K/render.cjs <project> preview`. Ask for ALL notes together with timestamps.
8. **Notes**: fix everything, smoke, then `render.cjs <project> preview --range a b --range c d` for the changed shots only (also any shot a shared change touches; if unsure, render all).
9. **Final** (user says go): start in background, paste `src/tools/render-progress.sh` in chat, make kit/thumbnail meanwhile. `sh K/heavy.sh node K/render.cjs <project> final`. Then loudness (-14 LUFS), copy to `videos/<slug>/<slug>.mp4`, `sh K/freeze.sh <slug>`.
   A late fix: `... final --range a b`. A crashed render: `--resume`, only if no code changed.

## Rules
- One heavy job at a time: everything GPU/ML goes through `K/heavy.sh` (8 GB M1).
- 1080p60 final, no Blender rendering (Blender only for modelling/posing). Everything saved under `videos/<slug>/`.
- No motion blur anywhere (user, 11-25): one render per frame, never add it back. Depth of field stays, per shot, via `lensAt(t)` (`amt: 0` = off).
- Test speed or looks on 3-4 s at 30 fps (`--fps 30`), never long 60 fps clips (user, 11-25).
- `render.cjs` prints `CHECK:` lines (one-frame flash, black frames): look at each before delivering.
- Cuts live in `shotCamera(SHOTS)`.
- `place(t)` must be a pure function of t. Optional assets may 404; scripts may not.
- Real models first, then camera/light/animation: `PLAYBOOK.md` §1–§6 (sources with no-key URLs, prep, licences). Cloud sessions (no GPU, no gitignored assets, no local voice/SFX): follow §9 and hand over. Hit-video code to learn from: `K/examples/`.
- Look rules: memories `rushborn-3d-short-look`, `3d-short-review-notes-bhh`, `shorts-safe-zone`, `real-proof-for-explanations`, `slow-mo-camera-gentle`.
