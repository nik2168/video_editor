---
name: 3d-story-skill
description: >-
  Make a 3D story documentary-explainer for any channel: 16:9, 4K30, 6–10 min, one natural cloned voice. The look
  is ref B (ocv5cNUzZt4) as rebuilt in the approved "Why the M1 MacBook Air Still Holds Up" (2026-12-04,
  the user's best video): realistic Three.js objects on spotlit studio sets with pinned labels and a moving camera,
  real source pages tilted with a yellow highlight on the quoted line, the subject company's own event clips with
  typewriter datelines, the user's own footage as proof with corner tags and red marker notes, HD keyed meme
  cutouts, phrase cards and data cards. Every picture shows exactly what the voice says; nothing repeats. Use for
  "3d story", "3d-story-skill", "like the M1 video", "ref B style", "hardware/tech explainer", "why X still holds
  up", "how X works" documentaries, product history, or any long-form that needs 3D objects plus real evidence.
  Not for 9:16 Shorts (use 3d-kit-skill), Fireship-style story-mode, paper-mode app reviews or explainatory-motion.
---

# 3d-story-skill

One subject, told like a documentary. Each claim names its source, then shows it: the real page, the company's own
clip, the user's own footage, or a 3D model of the thing. The 3D scenes explain mechanisms you can't film. Memes and
cards give the rhythm. The gold standard is `videos/m1-air-still-good/m1-air-still-good.mp4`. Watch its review
sheet at `src/hyperframes/kits/3d-story-kit/examples/m1-air-still-good/review-sheet.jpg` before starting.

Everything reusable is in the kit **`src/hyperframes/kits/3d-story-kit/`** (its `README.md` lists the files). A
video holds only its own `shots.py`, `video.json`, 3D modes and assets.

| Read | When |
|---|---|
| this file | always, first |
| `script.md` | writing the script (structure, voice rules, clip holes, pronunciations) |
| `edit.md` | writing `shots.py`: every shot kind with a copy-paste spec, chrome, beats, the uniqueness rules |
| `three.md` | writing a 3D mode: studio sets, camera, labels, helpers, models, the still-check loop |
| `sources.md` | official clips, source pages, memes, models, credits |
| `sound.md` | the mix |
| `qa.md` | review, captions, delivery checks, upload kit |
| `refs/README.md` | what ref B and the M1 film do, beat by beat |

## Defaults (user decisions; don't re-ask)
1. **Format.** 16:9, 3840x2160, 30 fps, 6–10 min (M1: 8:19). Long-form only; Shorts use `3d-kit-skill`.
2. **Voice.** A local clone on Qwen3-TTS **0.6B** Base (never 1.7B), one take per sentence group, no re-recording
   for pace. The voice is chosen per video: **ask the user once which voice** (folders in `src/assets/voices/`;
   M1 used `mark-el-6s` at rate 0.96).
3. **Third-party footage.** Only the subject company's **official** event and keynote clips (with their audio, as
   quotes). **No YouTuber or creator clips.** Anything else comes from the user's own recordings, real pages, stock
   with a licence, or 3D.
4. **3D.** Real downloaded models first (Sketchfab CC-BY via Objaverse, Poly Pizza, polyfork, BlenderKit; see
   `.claude/skills/3d-kit-skill/PLAYBOOK.md`). Simple props (plates, tiles, price tags) may be built in code.
5. **Assets.** Each asset, 3D mode, card and footage range is used once (`timing.py` enforces it). Memes ≥1080 px
   on the short side, about one every 13 s at most, big (right bleed, centre or full), never corner stickers.
   Never Pikachu or the skeptical kid.
6. **Packaging.** No AI or synthetic-content disclosure anywhere. One thumbnail named, no A/B test. Leave an
   approved thumbnail byte-for-byte alone.
7. **Machine.** 8 GB M1: one heavy job at a time (voice, Whisper, render). Never run them in parallel.

## Workflow (stop at every GATE)
All commands run from the repo root. `K=src/hyperframes/kits/3d-story-kit` (the kit root, as in every doc), `P=src/hyperframes/videos/<slug>`, `D=videos/<slug>`.
1. **Scaffold.** `python3 src/hyperframes/kits/3d-story-kit/new.py <slug> --title "…" --voice <name> [--recordings <path>]`.
   This makes `$P` (build/, film/, assets/) and `videos/<slug>/` (script.txt, config/, assets/, iterations/).
2. **Facts.** Every claim, number and date goes into `videos/<slug>/config/sources.md` with its URL. Prices name their
   market and configuration ("U.S., 256 GB"). Don't claim what you can't show (M1: no fps number for Control).
3. **Script** by `script.md`, in `videos/<slug>/script.txt`, with `/humanizer` as the last pass.
   → **GATE: the user approves the script.**
4. **Sources** by `sources.md`: official clips cut to `assets/clips/` (`# CLIP` names), pages captured with
   `node $K/build/evidence.cjs`, memes, models, own footage listed with safe seconds. Log every item for credits.
5. **Voice.** `.venv/bin/python $K/build/voice.py $P` (re-voice one take with `--reroll SECTION:HASH`). Play
   `$P/assets/voice/<section>.wav`. → **GATE: the user listens.** Fix only the lines they flag.
6. **Shots and 3D** by `edit.md` and `three.md`. Check each mode with `node $K/build/render.cjs $P still '<spec>' out.jpg t1 t2 t3`
   before cutting. `.venv/bin/python $K/build/timing.py $P` must pass, since it enforces anchors, uniqueness and clip lengths.
7. **Look sample.** `.venv/bin/python $K/build/cut.py $P --until 60 --name sample`, then `mix.py $P`, then
   `mux.py $P --name sample` → `$D/iterations/sample.mp4` (qa.md §2). → **GATE: the user approves the look.** Then build the rest the same way.
8. **Full cut.** `.venv/bin/python -u $K/build/cut.py $P --name full > $P/renders/full.log 2>&1` (background). Paste
   `src/tools/render-progress.sh $P/renders/full.log` for the user the moment it starts. If `shots.py` changes
   mid-render, re-cut just those pieces afterwards with `--redo opening-03,cores-04` (piece name = section id + two-digit shot index within the section, as `cut.py` prints them: `cut opening-03.mp4`; the join reruns).
9. **Review** by `qa.md`: `review.py` contact sheet, one tile per shot, each read against its line. Fix and `--redo`.
10. **Mix, mux, captions.** `mix.py` → `mux.py` (−14 LUFS) → Whisper on the final → `captions.py` → diff against
    the script.
11. **Deliver** in `videos/<slug>/`: `<slug>.mp4`, `script.txt`, `<slug>.en.srt`, `upload.txt` (chapters from the
    final timeline), `config/CREDITS.md`, and the thumbnail untouched. → **GATE: the user watches before upload.**

## Pre-render checklist
1. Frame 0 is the user's own footage or the hook visual. No intro, no logo sting, and music alone for at most ~3 s.
2. Every claim on screen or in the voice has a row in `sources.md`. Every page shot highlights the exact quoted words.
3. `timing.py` passes: unique anchors, no repeated visual or footage range, no shot under 0.45 s, no clip cut short.
4. Every 3D mode was checked as stills at three times. Labels sit inside the frame, nothing covers the hero, the
   hero fills the frame, and the scene isn't washed out.
5. Private details are blurred or cropped out (names, serials, notification text, file paths, reflections).
6. Every official clip has a dateline. Every page and chart carries its source line.

## Known traps (symptom → fix)
- Ink marks land in the wrong place → `marks` coordinates are in a **1920x1080** frame, not 4K.
- A circle drifts off its target → the screen recording scrolls. Drop the circle and use a tag, or pick a still moment.
- `timing.py`: "Expected a unique narration anchor" → that phrase occurs 0 or 2+ times in the section. Lengthen it,
  and match the script's spelling, since numbers are words ("nine hundred and ninety-nine").
- A downloaded model is one tangled mesh (hundreds of overlapping pieces) → build the object from boxes with `slab()`
  and use the model's own texture (M1's die).
- A spinning part orbits instead of spinning → re-pivot it on its largest welded piece (`spinner()` uses `hub()`).
- A glow looks dark → an emissive *map* multiplies. Set `emissiveMap = null` and use an emissive colour.
- A scene is washed out or flat → lower the spot `power`, roughen the hero, and move the camera so the floor grid shows.
- Shell loops break in zsh (`${ts//,/ }` doesn't split) → wrap them in `bash -c '…'`.
- Stills render in the wrong order → frame names sort lexically. Use `sort -t- -k2 -g`.
- A page shot fails with "no rects" → capture it with `evidence.cjs`, which writes `config/evidence.json`.
- An overlay PNG shows a file path → don't put `src` in a footage shot's chrome (cut.py's CHROME list leaves it out).
- `mix.py` crashes on a read-only array → `decode()` must return a copy (it does; keep it).
- An approved video must never be re-rendered by kit changes. Kit edits that change a look get a new spec option with
  the old behaviour as default, then a parity check against the M1 example (qa.md).
