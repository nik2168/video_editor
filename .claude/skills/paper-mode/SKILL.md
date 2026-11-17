---
name: paper-mode
description: >-
  Make a paper-mode video for Code Nik: a 16:9, 4:30–5:30 voice-over review of an app or OS feature ("this app fixes
  X"), built from the user's own screen recordings. Two looks from one kit: phrase cards (flat cream, one line of bold
  serif with one coloured word, hard cuts) between full-bleed recordings that punch in and spotlight one row; and card
  panels (white cards on a soft grid: option lists, pill lists with a filled payoff, verdict cards, a counting stat
  with bars, a logo pill, a word-by-word headline). Derived from Rogi's "This App Fixes MacOS" and a set of panel
  style frames. Use for "paper mode", "this app fixes", "app review", "Mac app video", "Rogi style", "phrase cards",
  "card panels", "screen-recording video", the macOS lane, or when any video needs these cards or panels as inserts
  (the kit works alone, 16:9 or 9:16). Not for story-mode videos, system-design episodes or explainatory-motion.
---

# paper-mode

One app, reviewed the way a person talks about a tool they use: what annoyed them, what the built-in way gets wrong,
what the app does about it, and which parts they never touch. The picture is the user's **own screen**, cut with
phrase cards that show the words being said.

Everything reusable lives in the kit **`src/hyperframes/kits/paper/`**. A video is a script, a voice, some recordings
and a few shot lists.

| Read | When |
|---|---|
| this file | always |
| `script.md` | writing the script: the 11 parts, word budget, hook shapes, the deep-tool pattern |
| `capture.md` | before any recording: the checklist, take naming, B-roll list |
| `edit.md` | writing shot lists: every shot type and card kind, cues, spotlight rectangles, pacing |
| `packaging.md` | title, thumbnail, description, upload kit |
| `refs/README.md` | the reference breakdown, beat by beat, with measured numbers |

## The decisions (user, 2026-11-10). Don't re-ask these.
1. **Same format, own content.** Structure, card style, UI treatment and rhythm follow the reference. Script,
   recordings, voice and B-roll are ours. Nothing from a reference file is reused: no footage, audio, wording or
   thumbnail word.
2. **Voice.** `nikhils-personal-voice`, no face camera. Where the panel look shows a talking head, the tile holds a
   recording or B-roll, or the panel goes full width.
3. **Length and shape.** 16:9, about 5 minutes. 170–175 wpm in complete sentences, so 780–900 words and 14–16 tools
   at most. The reference runs about 225 wpm with 22 tools: cut tools, don't speed up.
4. **Both looks, one video.** Phrase cards carry the talk. Panels are for comparisons, lists and numbers. Don't run
   a whole video on panels.

## House rules that apply
- **Facts.** Every tool claim is checked in the installed app and written to `input/<slug>/facts.md` before it is
  scripted.
- **Spoken like a person.** Complete sentences, caveats on screen and not in the voice, `/humanizer` as the last pass.
- **Recording.** Ask before recording the user's screen. Private paths and notifications stay out of frame.
- **Assets.** Any asset at most twice. Real marks only. Comparison stills from official pages only.
- **Machine safety.** Whisper, Qwen and renders run one at a time. Renders use `-w 2`.
- **Upload.** Nothing goes up before the user has listened. The synthetic-content flag stays off.

## Workflow (stop at each GATE)
1. **Use the app.** Install it, note the version. The user says which tools they actually use and what annoys them.
2. **`input/<slug>/facts.md`**, then **`input/<slug>/script.txt`** by `script.md` (one `## vo` section, `# CHAPTER`
   comment lines). → **GATE: script approved.**
3. **Project.** `python3 src/hyperframes/kits/paper/new.py <slug> --title "…"` (`--aspect v` for a Short).
4. **Capture** by `capture.md`: takes in `input/<slug>/rec/`, copies in the project's `assets/rec/`.
5. **Voice.** `.venv/bin/python src/hyperframes/videos/<slug>/build/voice.py` → `assets/voice/vo.wav`
   (grouped takes: GROUP 170, GAP 0.25, atempo 1.0). The user listens. → **GATE: voice approved.**
6. **Word times.** `.venv/bin/python src/hyperframes/kits/explainatory-motion/align.py src/hyperframes/videos/<slug>`
   → `build/words.json`. It runs three ASR passes one after another.
7. **Shot lists** by `edit.md`, one file per chapter in `build/shotlists/`. Then
   `python3 src/hyperframes/kits/paper/assemble.py src/hyperframes/videos/<slug>`. It prints cuts per minute and the
   share of each shot type, and warns about any phrase card that outlasts its phrase.
   - `npx hyperframes check` must show 0 errors. Its "line_unread" warnings on phrase cards are expected: a card
     shows words while they are spoken.
   - `npx hyperframes snapshot --at …` on every spotlight and every panel, and look at them.
   - Build chapter 1 first. → **GATE: look approved** (snapshots plus a render of the first minute).
8. **Sound.** `/real-sfx` with `build/events.json` as the cue list: a few soft pops on cuts, toggles and reveals.
   The stem goes to `assets/sfx/sfx.wav`; a bed, if the user wants one, to `assets/music/bed.wav`. The assembler
   picks both up.
9. **Render.** `npx hyperframes render -w 2 -o output/<slug>/<slug>.mp4`.
10. **QA.** Length 4:30–5:30, 14–18 cuts a minute, −14 LUFS, a Whisper pass that matches the script, a contact
    sheet beside `refs/sheets/`.
11. **Packaging** by `packaging.md`. → **GATE: the user listens before upload.**

## Pre-render checklist
1. Frame 0 is a phrase card with the first spoken words, or the app itself.
2. Every tool claim on screen or in the voice has a row in `facts.md`.
3. No phrase card holds past its phrase. No recording runs over 12 s without a punch-in or a spotlight.
4. Every claim is shown on a real screen within about 2 s of being said.
5. Each spotlight sits on the row being discussed: snapshot at its cue and look.
6. One gag at most per two minutes.
7. Nothing private is in any frame of any take.
8. `check` errors are 0.

## The kit at a glance
| File | Does |
|---|---|
| `new.py` | scaffolds a project; `--demo` builds the gallery, the kit's test |
| `assemble.py` | shot lists → `compositions/*.html`, `index.html`, `build/events.json` |
| `paper.css`, `paper.js` | both looks, 16:9 and 9:16; colours are variables on `.pm` |
| `thumb.py` | the paper thumbnail: icon, four glyphs, one word |
| `icons/` | 30 Lucide glyphs (ISC) for rows and thumbnails |

To see every component: `python3 src/hyperframes/kits/paper/new.py paper-gallery --demo`, assemble, render.
A rendered copy is `output/paper-gallery/paper-gallery.mp4`.

**In another kind of video.** The kit has no dependency on this skill's script shape. Scaffold with `new.py`, write
shot lists with numeric `at` times or phrase cues, render, and drop the MP4 into the other project as a clip; or
build the whole video here with panels only.
