# otis: the phrase map

The references look perfect because every spoken phrase already had a picture before anything was recorded. This step is that.
Worked examples: `refs/BEATS.md`. **Approved by the user together with the script; nothing is recorded before that.**

## 1. Write it
`videos/<slug>/config/beats.md` (scaffolded by `new.py`), one row per phrase, in order, covering every spoken word:

| phrase | picture | type | move | source | joke |
|---|---|---|---|---|---|
| i've had this mac for a year | laptop on black, our desktop on it | device | pull | rec/desktop.mp4 | |
| and it still can't snap | a window dragged to the edge, nothing happens | float | settle | rec/no-snap.mp4 | |
| a trillion dollar company | market cap on a finance page, the figure boxed | float | hl | page:finance | the number |
| forgot | the word, alone | cap | - | - | |

- A phrase is **2–10 words** (1–3 s). Split when the noun changes. Over 4 s with no move fails.
- `picture` names the exact thing, including what must be typed, open or lit. It becomes the recording instruction.
- `type` and `move` come from `edit.md` §3. `hold` means deliberately still.
- Write the script and the map together. If a line has no picture, **change the line**: a sentence that can't be shown is usually filler.

## 2. Pick the picture (first that fits)
1. **The thing itself**, doing it, in a real take.
2. **Its icon or the device.**
3. **The real row, number or setting** that proves it, lit.
4. **The vendor's own page**, the phrase boxed.
5. **A joke inside the UI**: a search query, a file name, a note, a notification we stage.
6. **The metaphor, made literal.** "Melts your battery" → the battery read-out at 1%, boxed. "Takes a lifetime" → the clock.
7. **The other OS** doing it in one click.
8. **A meme**, only on the punch word (`memes.md`).
9. **A caption**: opinions, turns, punch words. Last resort for anything else; at most 30% of the words.

Never: a clip that is only "about" the topic, a person at a desk, an abstract background, a chart we drew.

## 3. Rhythm
- Don't run three rows of the same type unless they are one travelling shot (page boxes, icon row).
- Hook: about one picture every 1.6 s (24 in 38 s in the reference). Features: one move per spoken step. Speed-run: one use per tool.
- Give the hook **one device that returns** for each item.
- Every feature ends on the shot it opened with, fixed.
- 2–3 jokes before 0:40; no 75 s stretch without one.

## 4. Check, then hand over
```bash
python3 src/hyperframes/kits/otis-kit/beats.py <slug>           # must print no FAIL; fix or justify each warn
python3 src/hyperframes/kits/otis-kit/beats.py <slug> --takes   # writes the recording list into config/shots.md
```
Read the picture column alone, top to bottom: the story should be followable with the sound off.
