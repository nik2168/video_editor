# otis: edit

Shot lists live in `src/hyperframes/videos/<slug>/build/shotlists/NN-name.json`, one per chapter:
`{"title": "...", "shots": [...]}` (plus `"dur"` in seconds when there is no voice). Build with
`python3 src/hyperframes/kits/otis-kit/assemble.py src/hyperframes/videos/<slug>`; it writes `index.html` and `build/events.json`
and prints the quality bar (every line must be `ok`). Never edit `index.html` by hand.
Shot lists are transcribed from the phrase map (`beats.md`), row by row. Every motion number is in `refs/MOTION.md`.

## 1. Pacing targets (from the study)
| | Target | Ref |
|---|---|---|
| Hard cuts | 10–15 a minute | 10.0–10.1 hard, 14–15 counting soft |
| Median shot | about 4 s | 4.0–4.3 s |
| Something changes on screen | every ~2 s | 25–33 changes/min (by picture difference; the assembler counts cues, so its figure reads higher) |
| Longest still frame | 4 s | 3–6 s |
| A camera move | 0.3–0.45 s, then dead still | 0.30–0.45 s |
| Jokes | 4–9 a video, widest gap ≤ 75 s | `memes.md` |

A cut every 4 s with moves inside the shot. Do not chase a faster cut rate; the test reels (23–32/min) are demos, not targets.

## 2. The four stages
| `bg` | What | Use for |
|---|---|---|
| `blue` | our blue wallpaper, concentric arcs | float shots (default). Most of the runtime. |
| `paper` | cream with warm waves | float shots of the older takes |
| `blue-dark` | its navy twin | float shots of light UI that needs contrast; the open and close |
| `void` | black | captions, memes, icons, mascot, keys, the other OS |
| `grad` | dark gradient | the app's intro: its icon, the icons it replaces, promise captions. Never with a recording. |
| `blur` | a recording, blurred (`src`, `from`) | captions that should not leave the demo, when no float is running |

`stage` / `stage-dark` are the old wave wallpapers: not for new videos. Blue lives in the wallpaper only. No accent colours. Text is white.

## 3. Shot types
Every shot takes `"at"`: a spoken phrase (found in `words.json`, searched forward), `"phrase|+0.6"` for an offset, or seconds from the chapter start. A shot ends when the next begins. Cue words are spelled as `words.json` has them ("10", "realized", "x").

**`cap`**: big captions, one hard-cut card per line.
```json
{"type": "cap", "lines": ["most mac users", "have *stockholm* syndrome", {"text": "one _app_", "at": "one app"}], "bg": "void"}
```
- **Size and colour (tracked 11-23):** 104 px, pure white. `{"text": "too loud", "punch": true}` = 165 px (200 for one word), for one or two punch words only. `_word_` = the glow word (New York bold italic; the user rejected the reference's hairline face), at most one a line, last in it. No accent colour. `{assets/img/x.png}` = an icon in place of a word.
- **3–6 words a line, up to 34 characters**: a running sentence cut into consecutive lines ("it gives you a" / "3-day free trial"). A longer line is split at word boundaries, each part cued on its own words.
- Motion: each word springs out of a mask (20% over, 4% under) and the line cuts away hard. `"pace"`: half a swing, 0.22 s; 0.15 for fast talk, 0.35 for slow. On `grad` words fade up instead. Words follow the line's speech pace, held to 0.065–0.12 s, so it never trails the voice.
- Over a recording or camera footage: `over` (one line) or `"caps": ["line", {"text": "line", "at": "phrase"}]` on a float (a run of lines). The **whole frame** goes to mush under them and clears at `until` / `caps_until`. Never over footage that is showing something.
- Captions are spoken words, lowercase, no full stop. Text gags that are not spoken ("it's called ⟨app⟩ btw") take a numeric `"at"`.
- At most 30% of the words get a caption (the assembler counts). More than that and they stop landing.

**`float`**: the recording on the stage, under one camera.
```json
{"type": "float", "src": "assets/rec/take.mp4", "from": 6, "crop": [678, 102, 1542, 1488],
 "cam": [{"at": "drag key repeat", "rect": [1118, 222, 1090, 740]}, {"at": "now when you", "rect": "full"}],
 "spot": [{"at": "all the way to fast", "rect": [1135, 240, 1055, 82], "until": "now when you"}],
 "over": [{"keys": "cmd + shift + h", "at": "press", "until": "boom"}]}
```
- `crop` is the window's rect in source pixels; all `rect`s are source pixels too. Get them from a frame: `ffmpeg -ss T -i take.mp4 -frames:v 1 f.png`.
- **Entrance**: hard cut, then the desktop settles 12% closer (0.38 s). `"in": "cut"` = no settle. `"start": rect | "full"` = where the camera already is when the shot continues the last one: **use it, with the last shot's rect, whenever one take carries on across a cut.**
- **`cam`**: 0.36 s to a rect, `"full"` (the whole stage) or `"screen"` (laptop only); `"d"` for a longer throw (0.42 for a big one). Zoom is capped at 3 (`"z"`). The frame never leaves the stage, so a rect near an edge sits off-centre, as in the references; `"free": true` lets black show. `"anchor": [x, y]` puts the rect's centre elsewhere (`[.4, .5]` leaves room on the right). `"tilt": [rx, ry]` leans it; return with `[0, 0]`.
- **`spot`**: the whole frame dims but one rect, with a 10% push if the shot has no `cam`. Clears by itself when keys or a caption come up, else at `until`.
- **`hl`**: the same, for a phrase or figure (feathered box, slightly lit). With `"hl_zoom": 1.8–2.2` the camera travels with it: the box stays put and **the page whips under it**, one stop per spec. The promise shot for any vendor page or settings list.
- **`over`**: keys light **on their spoken words** ("command", "shift", "h"); `"cues": [...]` when the voice says something else. Let the veil come up as the voice says "press".
- **`"full": true`**: a whole-desktop take filling the frame (set `"push": 1`), or camera B-roll (slow `push`). Takes `cam`, `spot`, `hl`, `over`, `caps` too.
- **`"device": "mac"`**: a whole-desktop take on a laptop on black. `"start": "screen"` then `cam` to `"full"` = the pull-out reveal; then push to a corner of the screen.
- A float over 2.5 s needs a move, spot, box or keys (the report names those that don't).

### Which move?
| The line is… | Move |
|---|---|
| naming a setting or row | `spot`, or `cam` if you can't read it at 320 px |
| a path ("System Settings, Keyboard, …") | one `cam` per word, landing as the cursor clicks |
| a number or a claim | `hl`; several in a row: `hl` + `hl_zoom` |
| a shortcut | `over` keys, 1.2–2 s, then the result |
| "everything", "the whole screen", a sense of scale | `cam` to `"full"`, or the laptop pull-out |
| a list of apps | `icons` + `focus` (they come back) or `chain` (one after another) |
| "replaces five apps" | `icons` + `hero` |
| "on Windows…" | `float` on `void`, `"in": "cut"`, one slow `cam` (`"d": 1.0`) with a small tilt |
| a punch word | the last picture blurs, `over` cap; or `cap` on void |
| a complaint about slowness or ugliness | tilt gag: `cam` to `"full"` with `"tilt": [6, -9]`, hold still |

**`keys`**: keycaps alone: `{"type": "keys", "keys": "opt + shift + up"}`. Prefer `over` on the running take. Names: cmd, opt, shift, ctrl, tab, enter, delete, esc, space, fn, up/down/left/right, tilde; anything else is shown as typed. Each turns white on its spoken word, else 0.35 s apart.

**`icons`**: `{"type": "icons", "bg": "grad", "icons": ["a.png", {"src": "b.png", "label": "$699", "sub": "macbook neo", "at": "six ninety nine"}]}` is a row of tiles, each with an optional label and small sub-line under it and its own cue. Tiles are 1024 px rounded squares (a project's `build/tiles.py` rounds logos and product photos into tiles). It is a row (2–5 icons; each hops up from below with a small turn and settles, left to right) for "Chrome, Arc, Zen" lists. With `"hero": "app.png"` it is the orbit, the "one app replaces these" shot: the hero pops in, the others **burst out from behind it**, drift round, **whirl one fast turn with motion blur**, then fall back in and the hero pulses. It needs at least 3.2 s (4–5 s is right). Real app icons only, 1024 px PNGs.
- **`focus`** (2–3 icons, no labels): `"focus": [{"i": 0, "at": "chrome"}, {"i": 1, "at": "arc"}]` slides the camera along the row. The hook's returning device: cut away to the proof, come back with `"in": "cut"` and `{"i": 0, "at": 0, "cut": true}`, pan to the next.
- **`chain`**: `"chain": true`, each icon with its own `"at"`: the camera flies past one to the next, the next two waiting off to the right. The cue is the moment the old one leaves. Allow 0.8 s an icon. A first hold over 1.1 s starts small and comes forward.
- **`over`** works on icons: the row goes to mush and the punch word rises.

**`wall`**: `{"type": "wall", "src": "assets/img/window.png", "n": 18, "w": 0.34}`. Copies of one thing pile up across the frame: ten windows, a wall of dialogs, a wall of comments. Use a real screenshot of the thing.

**`loop`**: `{"type": "loop", "a": "cut", "b": "paste", "b_at": "you paste"}`. Two short phrases with arrows drawn between them, for a cycle or a back-and-forth.

**Camera B-roll** (hardware videos): a `float` with `"full": true` fills the frame (cover), cuts in hard and pushes slowly (`"push": 1.06`), or takes `cam` rects in source pixels. Use it for hero shots, gameplay and anything shot on a camera; detail shots under spec talk stay a normal floating `float` (the "mix", user 11-21).

**Numbers and specs (refs: never a home-made table).** Show the real window or page as a `float` and add `"hl": [{"at": "phrase", "rect": [x, y, w, h]}, ...]` (source pixels): the window dims and one rect keeps its light inside a white glowing box, which glides to the next rect on its cue (`hl_until` to clear it). Push in with one `cam` first if the row is small. For comparisons use an `icons` row with labels (price under each product tile, "dual-core" under the Intel tile). `specs`, `bars` and `chip` still exist in the kit but the user rejected their look (m1-air-2027, 11-22: "too basic"); do not use them.

**`card`**: `{"type": "card", "bg": "grad", "src": "assets/broll/stock-x.mp4", "w": 0.4, "ar": 2.2, "text": "optional small line"}`. A clip or photo as a rounded card, 30–46% of the frame wide, centred. Stock footage and product photos go here, never full frame.

**`meme`**: `{"type": "meme", "src": "assets/memes/x.mp4", "from": 0, "w": 0.32, "audio": true}`. Always on the void, centred. See `memes.md`.

**`mascot`**: `{"type": "mascot", "move": "drop|tilt|shake|nod", "text": "seriously?"}`. The O drops in with a bounce, then does the move. See `memes.md`.

## 4. Recipes
**Hook (first ~35 s, about one picture every 1.6 s):** subject as `icons` (0:00, first word) → `focus` on item one → its annoyance as a `float` settling in → literal joke inside the UI or `device` pull-out → `hl` on the proof → back to the row → … → punch word over blur → meme on the pivot → the hero icon → promise as `hl` + `hl_zoom` over the vendor page, one stop per number.

**Feature (12–25 s, 5–7 moves, usually one take):**
1. `float` settles: the annoyance happening. 2–4 s.
2. `"start"` where you left off; one `cam` / `spot` per spoken step.
3. `over` keys if it's a shortcut; the result appears on the payoff word.
4. `cam` `"full"`: the opening framing again, fixed. 1.5–3 s.

**Speed-run:** 6–8 s a tool: push to it, one real use, hard cut. No spots, no memes; the joke is typed in the take.

**New app:** `icons` (one, `hop`) or orbit on `grad`, then its window. Never open on the window.

## 5. Recordings
`capture.md`.

## 6. Sound
- Voice at −14 LUFS on the final mix (theirs sits near −18; ours matches the channel's earlier videos).
- No SFX on captions. Soft pop on icons and keycaps, a soft swoosh on the big camera moves only (pull-out, whip), nothing on a hard cut. Nothing bright or repeated.
- Real app sounds (typing, a click that matters) come from the screen take, in a gap in the voice, loud.
- Bed under the opening 20–30 s only (`assets/music/bed.wav`, `musicVolume` in `otis.json`), out by the first feature.
- `/real-sfx` reads `build/events.json`: `cut`, `cam`, `spot`, `keys`, `cap`, `meme`.

## 7. QA before showing anyone
- `npm run check` in the project. Warnings named `nested_structure_needs_subcomposition` are expected from this kit.
- `npx hyperframes snapshot --at <times>`: one frame per shot type used; read them.
- After the render: `.venv/bin/python .claude/skills/story-mode/study.py --self videos/<slug>/<slug>.mp4` and compare cuts/min, median shot and longest static run with §1 (ignore its Fireship verdict lines).
