# otis: memes and jokes

Evidence: `refs/README.md` ("Memes and jokes"). The three reference videos carry 7, 4 and 9 jokes.

## 1. The one rule
**A joke is the punchline of a line that was just spoken.** If you can delete the insert and the sentence before it loses nothing, the insert is decoration: cut it.
Write the line first so that it sets something up ("it takes about three business days"), then pick the insert that finishes it.

## 2. Where they go
| Zone | How many | Notes |
|---|---|---|
| Hook, first 40 s | 2–3 | One on the unfair generalisation, one in the complaints, one on the pivot. |
| Feature block | 0–1 per feature, most have none | Demos run clean for 30–75 s. A joke here must be about the feature. |
| Speed-run / price turn | 1 | The turn itself is the joke ("this is taking so long"). |
| End | 1 | The fixed sign-off. |

Total 4–9. Widest gap 75 s; `assemble.py` prints the widest gap between `meme` and `mascot` shots.

## 3. The forms
| Form | Kit | Use |
|---|---|---|
| **Meme card** | `meme` | A clip or still, 25–35 % of frame width, centred on the void, 1–3 s, **hard cut in and out, no entrance**. Never full-bleed, never in a corner, never over a recording. |
| **Mascot beat** | `mascot` | The melting O drops in and reacts: `shake` = no / disbelief, `tilt` = suspicious, `nod` = approval, `drop` = arrival. With `"text"` for a two-word reaction. Our stand-in for a face. At most 3 a video. |
| **Text gag** | `cap` with a numeric `at` | A line in the caption font that is *not* spoken: an aside to the viewer. One or two a video. |
| **In the UI** | a normal `float` | The joke is inside the recording: the search query you type, the file names, the note you write, what plays in the window. Free, and the most "ours". |
| **Icon line** | `icons` | Not a joke by itself; the setup for one (three browsers in a row, then the caption). |

## 4. In-UI jokes
Plan them at the recording stage and list them in `config/shots.md`. Good slots: any search box, any text field, file and folder names, a note, a timer label.
Keep them dry and harmless (sleep, procrastination, the app itself). Nothing about real people, nothing that reads as a real personal detail.

## 5. Sound and timing
- A clip with its own sound plays with `"audio": true` and the voice **pauses for it**: leave a 1.5–2 s gap in the script (`# GAP 1.8`). Confirm the gap really exists in `words.json` before cueing the clip; otherwise use a silent clip under the voice.
- A still or a silent clip sits under the voice; cut to it on the punch word, hold 1–1.5 s.
- No stinger SFX on a meme. The clip's own sound or nothing.

## 6. Sourcing and rules
- Library first: `src/assets/memes/INDEX.md` (stills) and `src/assets/memes/video/INDEX.md` (clips, with licences). Fetch more with `src/tools/fetch_memes.py` and `fetch_video_memes.py`; add what you keep to the index and to `CREDITS.md`.
- Copy the file into the project's `assets/memes/`.
- **Never** Pikachu or the skeptical kid. **Every asset once per video.** Real footage and real stock only, nothing AI-generated.
- Do not reuse a meme the reference channel used (see the sheets). Prefer a clip whose burned-in caption or action repeats the spoken punch word.
- Keep a per-video list of memes used in `videos/<slug>/config/` so the next video does not repeat the last one's picks.
