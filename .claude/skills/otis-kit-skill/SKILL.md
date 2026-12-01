---
name: otis-kit-skill
description: >-
  Make a video for the Otis channel (@otisnik): a 16:9, 3–5 minute voice-over video about an app, an OS,
  a browser or a set of tips, on Mac, Windows or anything else with a screen. The look: the real window
  on our own wallpaper stage under one fast camera (short moves, dead holds), white lowercase captions, keycaps
  that light on their spoken words, whole-frame spotlights and page highlights, memes small on black as
  punchlines, the melting O reacting. Every spoken phrase gets its own picture, planned before recording. The script: confession, unfair generalisation, three complaints,
  a spec-sheet promise, features as annoyance → exact path → payoff, a speed-run, a flat price, a one-line verdict.
  Patterns learned from a study of three @itsreziee videos; nothing of theirs is reused.
  Use for "otis video", "otis", "app review", "mac tips", "windows tips", "browser review", "this app…",
  "top 1% use…", or an Otis thumbnail, title or script. Not for Code Nik paper-mode, story-mode or Shorts.
---

# otis

The kit is `src/hyperframes/kits/otis-kit/` (`new.py`, `beats.py`, `assemble.py`, `otis.css`, `otis.js`, `thumb.py`).
Past recordings (camera, screen, POV) with what is in each, safe seconds and privacy warnings: `backup/recordings/INDEX.md`.
Drawn screens, when a video uses no recordings: `node <kit>/screens/terminal.cjs take.json` (replays a captured Claude Code session (asciicast) as a Mac terminal, warns if the username shows), `node <kit>/screens/web.cjs pages.json <outdir>` (real pages in a drawn browser bar). `shotlib.py` = helpers for writing shot lists (example: `videos/claude-skills-top1/build/shots.py` under `src/hyperframes`).
Read `refs/BEATS.md` (how the references pick pictures) and `refs/MOTION.md` (how they move) once before the first video of a session.

| File | Read it when |
|---|---|
| `script.md` | choosing the angle, writing hooks, writing or reviewing the script |
| `beats.md` | **always, with the script**: one picture per phrase, before recording |
| `capture.md` | before any recording |
| `edit.md` | writing shot lists: every shot type, pacing targets, zoom and caption rules, sound |
| `memes.md` | placing any joke, meme or mascot beat |
| `packaging.md` | thumbnail, title, description, tags |
| `refs/` | `BEATS.md` worked examples, `MOTION.md` measured motion, `README.md` the numbers |

## The decisions (user). Don't re-ask these.
- **Match the references' style exactly; copy none of their content** (11-21, 11-22, 11-23).
- **Look:** our blue wallpaper (`blue`, `blue-dark`; user 11-23), black void, the dark gradient for icons. **Blue in the wallpaper only.** Captions 104 px, pure white, spring, lowercase, at most 5 words a line, about 30% of the words; never over footage that is showing something; heavy smooth blur behind any that sit on a recording.
- **Camera:** 0.3–0.45 s moves, then dead still. Stage and window move together. Nearly every recording shot has a planned move, spot, box or keys.
- **Numbers and specs:** the real window or page with a glowing box. Never a home-made table, bar or chip drawing.
- **Voice:** `nikhils-personal-voice` (Qwen), **one take per group** (`TRIES = 1`), about 214 wpm (`script.md` §5 for the listen test). A recorded `vo.wav` can be dropped in instead.
- **Length:** 3–5 min, 650–1,050 words, counted. Prices in US dollars.
- No SFX on captions; real app sounds get a gap and play loud; soft SFX only; a licence-clean bed under the opening only; one thumbnail, never an A/B test; final can be 4K.

## The quality bar
What makes the references look perfect, and how each is checked. A video that misses one isn't done.
| # | Point | Check |
|---|---|---|
| 1 | Every phrase has its own literal picture | `beats.py` has no FAIL; the picture column reads as a story with the sound off |
| 2 | Motion from the camera, in short snaps | `assemble.py` quality bar: nothing still over 4 s, every recording has a move |
| 3 | A very small visual kit | one stage, black, one caption style; colour only from real icons and UI |
| 4 | One thing at a time | at any frame you can name the single thing being looked at; the rest is dim, blurred or out of frame |
| 5 | Recordings planned for the edit | takes match `config/shots.md`; annoyance and fix share a framing |
| 6 | Jokes pay off a spoken line | delete-the-joke test (`memes.md` §1); 2–3 before 0:40 |
| 7 | No filler | `script.md` §7 filler pass; features 12–25 s: annoyance, exact path, payoff |
| 8 | A broad topic | the title needs no app name; `script.md` §1 |

## Never copy
These are theirs. Our version of each pattern is in the right column of the last table in `refs/README.md`.
- Their wallpaper (cream with warm concentric arcs), their avatar and its emoji hands, their gradient, their hand-drawn arrow labels.
- Their pivot line ("after another 3 a.m. … I found …") and their sign-off ("See you." + the running clip).
- Their meme picks, their typed joke queries, their thumbnail words and layouts pixel for pixel.
- Their sentences. Take the beat, write the line fresh.

## House rules that apply
- Facts first: every claim checked in the installed app (`videos/<slug>/config/facts.md`), price and size from the vendor, dated.
- Check saturation before a topic (yt-dlp `ytsearch` + GitHub/HN). A plain review of a saturated app loses; a broad
  "how people use the OS" angle beat both single-app reviews in the study.
- Asset rules: never Pikachu or the skeptical kid; every asset once per video; real stock only.
- One ML job at a time (voice, Whisper).
- Files: code in `src/hyperframes/videos/<slug>/`, everything else in `videos/<slug>/` (`script.txt`, `config/`, `assets/`, `thumbnails/`, `iterations/`).

## Workflow (stop at each GATE)
1. **Angle.** Research the topic and saturation, then offer 3 angles, each with a title and a hook (`script.md` §1). **GATE: user picks.**
2. **Scaffold.** `python3 src/hyperframes/kits/otis-kit/new.py <slug> --title "..."`.
3. **Facts.** Fill `videos/<slug>/config/facts.md` from the installed app.
4. **Script + phrase map.** Write `videos/<slug>/script.txt` (`script.md`) and `config/beats.md` (`beats.md`) together, `/humanizer`, count words, `beats.py <slug>`. **GATE: user approves both.**
5. **Recordings.** `beats.py <slug> --takes`, record by `capture.md` (or ask the user to), copy takes to `assets/rec/`, note window, spot and box rects.
6. **Voice.** Three-line listen test first (`script.md` §5). Then `.venv/bin/python src/hyperframes/videos/<slug>/build/voice.py`, then `kits/explainatory-motion/align.py` → `build/words.json`.
7. **Shot lists.** One JSON per chapter in `build/shotlists/`, straight from the phrase map (`edit.md`). `python3 src/hyperframes/kits/otis-kit/assemble.py src/hyperframes/videos/<slug>` and fix every FAIL in its quality bar.
8. **Look.** `npm run check`, then `npx hyperframes snapshot --at ...` on every shot type used. **GATE: the first 60 s rendered for the user.**
9. **Sound.** `/real-sfx` from `build/events.json` (cuts, cams, spots, keys, memes). Bed under the opening only.
10. **Render.** `npx hyperframes render -w 2 -o videos/<slug>/<slug>.mp4`; QA with `story-mode/study.py --self`.
11. **Packaging.** `packaging.md`: one thumbnail, title, description, tags, chapters.

## Pre-render checklist
- [ ] `beats.py` and the `assemble.py` quality bar: no FAIL. Cuts 10–15 a minute over the whole video (a dense hook runs higher).
- [ ] Hook: the subject on screen in the first second; 2–3 jokes before 0:40; the app or the promise by 0:30; one device that returns.
- [ ] A feature's first shot shows the whole window before any push; its last shot is the first one, fixed.
- [ ] Captions white, at most 5 words, never over an unblurred recording.
- [ ] No asset twice. Nothing from the never-copy list. No blue outside the wallpaper.
- [ ] Voice paused under every meme clip that has its own sound.
- [ ] Same sign-off as the last Otis video.

## The kit at a glance
`python3 src/hyperframes/kits/otis-kit/new.py otis-showreel-2 --demo` builds the silent showreel (any unused slug).
`src/hyperframes/kits/otis-kit/examples/otis-ref-match/` is the narrated v2 test: copy from its shot list when writing a real one.
Shot types: `cap`, `float` (+ `start`, `cam` with `anchor`/`tilt`, `spot`, `hl` + `hl_zoom`, `over` keys/caption; `"full"`; `"device": "mac"`), `keys`, `icons` (row + `focus`, `chain`, orbit), `wall`, `loop`, `card`, `meme`, `mascot`.
`otis.json` `"v": 2` turns the measured motion on; projects without it (m1-air-2027, otis-patterns) build as they always did.
Voice: `build/voice.py` opens cold (0.3 s head). A `# GAP n` line did not open a gap in the first test (0.77 s where 1.6 s was asked); check `words.json` before cueing a meme with sound into a gap.
