---
name: explainatory-motion
description: >-
  Make an explainatory-motion video for Code Nik: a 3D toy-diorama motion-graphics style that works for Shorts (9:16)
  and long videos (16:9, 5–8 min). A bobblehead cutout of the real person on a keynote stage, physical props (gilded
  frame, money tunnel, hanging wood sign, cash-brick towers, a split dollar, a phone counting up), chunky extruded
  3D type that rises and drops letter by letter, a perspective camera that dollies, whips, orbits and zooms through,
  and a synthesized 808 trap bed that drops down before every reveal and booms back up on it, with foley on every
  hit. Built from the jensen-myth-v2 Short (the user's 95% target). Use for "explainatory motion", "the Jensen style",
  "3D motion graphics", "bobblehead explainer", "myth video", "everyone thinks X / that's actually wrong", "make it
  like the motion ref", or any money/tech explainer that needs this look, Short or long. Not for The Tech Report
  (story-mode) or system-design episodes.
---

# explainatory-motion

One real story or idea, told with **real numbers** in a 3D diorama. A real person becomes a bobblehead and the
facts become physical props. The camera never stops moving, and the sound punches every reveal.

**The look comes from** a reference Short (`input/shorts_ref/AQOp….mp4`, Steve Jobs; frame sheets in
`refs/sheets/`) and from our own rebuild of it, `output/jensen-myth-v2/` (29 s, the benchmark). Everything
reusable lives in the kit **`src/hyperframes/kits/explainatory-motion/`**. A video is a few shot lists plus a voice.

| Read | When |
|---|---|
| this file | always |
| `script.md` | writing the script: hook templates, Short vs long shape, reveal beats |
| `edit.md` | writing shot lists: sets, camera legs, type, slots, props, overlays, pacing |
| `sound.md` | the bed, drops and boosts, foley, the mix |
| `refs/README.md` | the ref breakdown, the v1 → v2 lessons, every gotcha |
| `examples/jensen-short/` | a complete, working shot list (the v2 Short) |

## The decisions (user, 2026-10-30). Don't re-ask these.
1. **One style for both formats.** Shorts are 9:16 at 1080×1920 (`"aspect": "v"`). Long videos are 16:9 at
   1920×1080 (`"aspect": "h"`), 5–8 min. The same sets work in both, and the kit re-lays them out per aspect.
2. **Sound.** The bed runs the **whole video** in both formats and is ducked under the voice. Before every
   chapter reveal it drops down (tape-stop, a filtered pad, a riser and a reverse cymbal), then booms back up on
   the reveal word.
   - Shorts run the "full" groove.
   - Long-form runs calmer "calm" bars between reveals and boosts for 4 bars after each one, so 6 minutes don't
     wear the listener out.
   - This overrides the older "no music in Shorts" default, for this style only.
3. **Story shape.** A general style. The default hook is the myth-bust: "Everyone thinks X → that's actually
   wrong → the real number". The other templates are in `script.md`.
4. **Quality bar.** The benchmark is jensen-myth-v2. The user rated v1, flat cards and a single slow camera, at
   "40–50% of the original". Every scene needs depth (3D sets, parallax, DOF), a moving camera, precise
   word-locked hits and a sound for every visible action.

## House rules (carried from the channel; still hold)
- **Voice.** `personal_bold_voice` (Qwen clone) through `build/voice.py`, with GROUP 220, GAP 0.1 and atempo 1.1
  (the faster long-form settings). Then `src/tools/voice/pro_voice.py --no-denoise --amount 0.8`. A.I. is spoken
  "A.I.", and new names go in the `SAY` table.
- **Facts.** Every number lives in `input/<slug>/facts.md`, tagged [V] (verified at the source URL) or [S]
  (secondary). Use primary sources (filings, the company's page, Forbes for net worth with its date). An estimate
  says so on screen ("Forbes estimate · Oct 2026").
- **Real marks only.** Logos come from Wikimedia Commons or the company's press kit, never redrawn. People are
  real photos cut out with `hyperframes remove-background`. Credit CC BY / BY-SA in the description.
- **Spoken like a person.** Complete sentences ([[natural-spoken-scripts]] in memory), numbers written as words,
  and a `/humanizer` pass before the gate. Explain things industry-wide ([[generic-explanations]]).
- **Machine safety.** Whisper, Parakeet, Qwen and renders run **one at a time**. Renders use `-w 2`.
- **Versions.** A refinement goes into a new folder (`<slug>-v2`), and the original stays untouched.
- **Upload.** The "altered or synthetic content" flag stays **off**.

## Format at a glance

| | Short (`v`) | Long-form (`h`) |
|---|---|---|
| Length | 25–60 s (benchmark 29 s) | 5–8 min |
| Words | 70–170 (≈ 165 wpm with the v2 settings) | 800–1,300 |
| Structure | hook → turn → 2–3 proof beats → payoff number → question CTA | cold open (a Short-style hook, ≤ 30 s) + 4–7 chapters + payoff + CTA |
| Scenes | a new set every 3–6 s, a camera leg every 1–2 s | a new set every 4–10 s, a camera leg every 2–3 s |
| Longest still frame | ≤ 2.5 s | ≤ 4 s |
| Reveals (drop → boost) | 1–2 | one per chapter, plus the cold open |
| Type | ≤ 4 words a line, 88–240 px | ≤ 6 words a line, column on the left beside the subject |
| Bed | `full` groove, boost after each reveal | `calm` bars, 4 boost bars after each reveal, progression changes per chapter |
| Loudness | −14 LUFS, ≤ −1 dBTP | same |
| End | question CTA + comment box, loops to frame 0 | payoff + CTA + 5 s end card |

## Workflow (stop at each GATE)
1. **Topic and angle.** It needs a named actor, a surprising number and a "that's actually wrong" turn. Check the
   trend with the yt-dlp search in story-mode's step 1.
2. **`input/<slug>/facts.md`.** Every claim with its URL and a [V]/[S] tag. Also list the assets to get: the
   person's photo (Commons, a clear face, shoulders visible), logos and prop images.
3. **`input/<slug>/script.txt`.** A single `## vo` section (long-form: still one section, chapters marked with
   `# CHAPTER <name>` comment lines). Follow the format in `script.md`, then run `/humanizer`.
   → **GATE: script approved.**
4. **Project.** `python3 src/hyperframes/kits/explainatory-motion/new.py <slug> --aspect v|h --title "…"`. Then:
   - Cutouts: `npx hyperframes remove-background <photo> -o <cutout.png>` for people. Objects use GrabCut
     (`refs/README.md`).
   - The rig: `uv run -q --with "opencv-python-headless<5" --with pillow python src/hyperframes/kits/explainatory-motion/rig.py <cutout.png> src/hyperframes/videos/<slug>/assets/img/rigs/<name>`.
     Look at `preview.png`. If collar shows on the head or the chin is cut, rerun with `--poly`/`--pivot`.
   - Fill in `subjects` in `build/em.json`.
5. **Voice.** `.venv/bin/python src/hyperframes/videos/<slug>/build/voice.py`, then `pro_voice.py` →
   `assets/voice/vo-pro.wav` (48 kHz).
6. **Word times.** `.venv/bin/python src/hyperframes/kits/explainatory-motion/align.py src/hyperframes/videos/<slug>`.
   It runs medium.en, small.en and Parakeet one after another. For every word it lists as disagreeing that a hit
   keys off (a slam, a reveal, a counter), run `--probe a b` and pin it in `build/word_fix.json`.
7. **Shot lists.** `build/shotlists/NN-name.json`, one per section (`edit.md`). Then
   `python3 src/hyperframes/kits/explainatory-motion/assemble.py src/hyperframes/videos/<slug>` and
   `.venv/bin/python src/hyperframes/kits/explainatory-motion/sound.py src/hyperframes/videos/<slug>`.
   - `npx hyperframes check` must show 0 errors.
   - Snapshot every scene (`npx hyperframes snapshot --at …`) and look at it.
   - Long-form: build the cold open first as a **style test**.
   → **GATE: look approved** (snapshots plus a short render of the hook).
8. **Render.** `npx hyperframes render -w 2 -o output/<slug>/<slug>.mp4` (motion blur is on in the root).
9. **QA.** `.venv/bin/python .claude/skills/explainatory-motion/qa.py output/<slug>/<slug>.mp4 src/hyperframes/videos/<slug>`.
   It checks the longest still, loudness and peak, and a drop → boost on every reveal. Compare a contact sheet
   with `refs/sheets/`.
10. **Packaging.** `/yt-package` for the title and thumbnail. The thumbnail is a snapshot of the hero frame
    (bobblehead + the big 3D word) with the topic text. Credits come from `assets/img/em/CREDITS.md`, the kit's
    `sfx/CREDITS.md` and your own sources. Write the description with sources, then turn the synthetic flag off.

## Pre-render checklist
1. Frame 0 already shows the subject (the blur-in dolly), and the first spoken words are on screen.
2. Every number on screen traces to facts.md. Estimates are labelled.
3. Every scene's camera moves, and no still frame runs over the format limit.
4. Every slam, letter drop and counter lands on its spoken word: snapshot at the word time and look.
5. Every reveal has `"reveal": {"at", "from"}`, and `qa.py` finds its drop → boost.
6. Text never covers the face. Text sits behind the bobblehead only when it reads anyway.
7. The `check` errors are 0. Contrast warnings on text that is still blurring in or out are fine.
8. −14 LUFS and ≤ −1 dBTP. The voice stays clearly on top (`build/stems/` to inspect).

## Files in this skill
- `script.md`, `edit.md`, `sound.md`, `refs/README.md`: see the table above.
- `examples/jensen-short/`: `em.json`, `word_fix.json`, `sound.json` and `shotlists/01-short.json` for the v2 Short,
  written against the kit.
- `refs/sheets/`: the ref at 10 fps (0–9 s), its spectrogram, the v2 render at 4 fps and its spectrogram, and a 16:9
  kit test sheet.
- `qa.py`: QA on a render.
