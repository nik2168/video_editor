# Edit: shots.py, every shot kind, chrome, beats

The edit is data. `src/hyperframes/videos/<slug>/build/shots.py` maps each script section to a list of
`(anchor, spec)` shots, and `timing.py` turns that into `build/timeline.json` against the real voice takes. The M1
example (`src/hyperframes/kits/3d-story-kit/examples/m1-air-still-good/build/shots.py`, 93 shots) uses every kind
below. Copy from it.

## The grammar
```python
SHOTS = {
  "opening": [
    (0, {"kind": "cam", "src": CAM + "lid-top.mov", "in": 0}),                  # 0 = section start (after the lead)
    ("So let's throw", {"kind": "cam", "src": CAM + "game.mov", "in": 0.5,       # starts on the first word of the phrase
                        "tag": "Control · on this M1 Air"}),
    ("Now, a game like this", {"kind": "three", "mode": "blower", "cap": "A typical laptop blower fan",
                               "beats": ["you'd hear it"]}),                     # -> spec["beat_times"] = [seconds into shot]
  ],
}
CLIP_META = {"clip-jobs-intel": {"framed": True, "dateline": ["6 JUN 2005", "WWDC · San Francisco"]}}
CHAPTERS = {"opening": "Where's the fan?"}
```
- **Anchor**: a phrase spoken **exactly once in its section**, matched on words (case and punctuation ignored, after
  the `say` mapping). A shot runs until the next shot starts. Shots closer than 0.45 s fail.
- **beats**: phrases inside the shot. Each becomes a time in `spec["beat_times"]`, which modes and cards use to time
  their reveals to the words. A beat phrase must also be unique in the section.
- **Quote clips** come from `# CLIP name` lines. Don't list them in SHOTS; timing.py inserts
  `{"kind": "clip", "src": name}` at the hole and fails if the next shot would cut it short. `CLIP_META[name]` adds
  `framed`, `dateline`, `tag` or `crop`.
- **Pacing.** M1 averaged 5.4 s a shot (11 cuts a minute). Footage and memes run 1.5–5 s. A 3D scene may hold
  6–18 s only if its beats keep changing the picture every 2–4 s. One idea per shot: when the voice moves on, cut.
- **What to show for each line**, in order of preference: the company's own clip or page that proves it, then the
  user's own footage of the thing, then a 3D scene of the mechanism, then a card for numbers, lists and comparisons,
  then a meme for a reaction beat. Never decoration. If no picture fits the line, change the line.

## Uniqueness (timing.py enforces)
Identity = kind plus the first of `mode`, `file`, `text`, `src`. The same identity may appear once. Footage kinds
(`cam`, `stock`, `event`/`apple`) may reuse a file only for **disjoint source seconds** (`in` .. `in` + length).
Cards without those keys are unique per kind, so one `chart` per video. A second use of a kind needs a different
`text` or `file` and must still look different. Don't repeat a camera move or a hardware reveal: if two 3D shots
show the same object, they show different things happening to it.

## Footage kinds (cut by ffmpeg in cut.py)
| kind | source | fields |
|---|---|---|
| `cam` | the user's footage under video.json `recordings`, or `"@name.mp4"` = a prepared copy in `<project>/assets/video/` (masked or cropped) | `src`, `in` (s), `crop` [w,h,x,y] in source px (before scaling), `framed` (fit into a card, 1700 px tall on near-black: for screen recordings, 4:3 archives, settings windows), `grade: "thermal"` (false-colour heat look), `push` (zoom over the shot, default 0.035), `audio` (keep its sound, sound.md) |
| `stock` | licensed stock b-roll, same folder rules | same as cam |
| `event` | the company's official event footage, **muted** under narration (`apple` is the M1 name for it; both work) | `src` (file in `clips_dir`), `in`, `dateline` |
| `clip` | auto: an official quote with its own audio | styled by `CLIP_META` |
| `meme` | `<delivery>/assets/memes/` | `place`: `right` (default, bleeds right), `center`, `left`, `full` (unkeyed, fills frame); `key: true` (green-screen chromakey `0x00ff00:0.16:0.06` + despill); `scale` (height = 2000 px × scale); `bg`: `light`/`dark` studio backdrop behind a keyed cutout; `in` |

No kind has a length field: a shot lasts from its anchor to the next shot's anchor, so a 3 s event cut means the
next anchor comes about 3 s later. `src` is a file for footage kinds and a display line (bottom-right source) for
graphic kinds. `clips_dir` in video.json is the folder for clips and event footage (`assets/clips` by default; M1
used `assets/apple`). Footage holds its last frame if the shot outlasts the source (`tpad`). The push-in continues, so a short source is
fine.

## Graphic kinds (rendered by film/kinds.js and film/cards.js)
| kind | fields |
|---|---|
| `three` | `mode` (a key of the video's `film/modes.js`) plus that mode's options; `beats`. three.md |
| `page` | `file` (name in `assets/evidence/`; its line boxes come from `config/evidence.json`, sources.md), `src` ("Apple Newsroom · 22 Jun 2020"), `tilt` [rx, ry] deg (default [9, -14]), `zoom` [from, to] (default [1.08, 1.32]), `dark` |
| `photo` | `file` (path under `<delivery>/assets/`, e.g. `evidence/ifixit-…jpg`, `img/…png`), `set` light/dark/paper, `w` (px at 1920 scale, default 1500), `at` [dx, dy] offset, `pan` [dx, dy] over the shot, `rot` (default −1.5°), `zoom` [from, to] (default [1, 1.08]), `polaroid`, `bare` (no card frame, for cutout PNGs) |
| `phrase` | `text` (one short line, condensed caps), `marker` (red handwritten aside), `markerAt` (s, default 0.7), `dark` |

## Cards (film/cards.js; all text comes from the spec)
Tested examples of every card are in `src/hyperframes/kits/3d-story-kit/film/gallery.json`. Render them all with
`.venv/bin/python src/hyperframes/kits/3d-story-kit/build/gallery.py <project> sheet.jpg`.
| kind | what it shows | fields | beats |
|---|---|---|---|
| `years` | a big year counting along a timeline | `from`, `to`, `label` | — |
| `transitions` | three dated cards with arrows; the middle one is circled | `items` [[year, name] ×3], `note` (grey line under the last) | 1: circle and lift the middle card |
| `price` | two receipts dropping in, totals highlighted | `items` [[title, date, detail, price] ×2], `marker` | 1: second receipt |
| `burst` | an activity line with one spike, then a long flat wait | `label` (axis title), `cap` | — |
| `trio` | three cutout images: big, then medium drops in, then small pops | `files` [3 PNG paths under delivery assets], `notes` [note1, note2] | 2: second, third |
| `budget` | one bar split into three parts of a fixed total | `total`, `unit`, `parts` [[name, value] ×3], `cap` | 2: parts two and three |
| `recap` | three numbered rows, then "=" and a big result | `items` [3], `result` | 3: rows two and three, then the result |
| `chart` | two bars (value 900 = full height), labels, a bracket and marker | `bars` [[name, value, label] ×2], `marker`, `src` | 1: second bar |
| `throttle` | performance vs temperature lines across two phases | `labels` [phase1, phase2, line1, line2], `cap` | 1: phase switch |
| `universal` | two slabs side by side; one is picked | `title`, `items` ["Name · sub" ×2], `marker` | 1: the pick |
| `pressure` | a green area graph in a window | `title`, `marker`, `cap` | 1: tick and marker |
| `checks` | a checklist on paper, ticked in turn | `title`, `items` [3] | 2: ticks two and three |

For a card the kit doesn't have, add it to the video's own `film/cards.js` and pass it in `scene.html`:
`boot({ MODES, CARDS })`. Promote it into the kit only when a second video needs it, and add a gallery entry then.

## Chrome (any kind)
| field | look |
|---|---|
| `tag` | black corner tag, top left, red offset shadow ("MY OLD INTEL MACBOOK AIR"). `tagGold` for a gold shadow |
| `cap` | centred condensed caption near the bottom ("A TYPICAL LAPTOP BLOWER FAN"). On 3D shots it states what the object is |
| `src` | typewriter source line, bottom right ("Tom's Guide · 18 Nov 2020"). On graphic kinds only; never on footage |
| `dateline` | typewriter two-line block, bottom left: `["15 JAN 2008", "Macworld · San Francisco"]`. Every official clip has one |
| `marks` | red marker notes and ink. In **1920x1080 coordinates** (half the 4K pixel): `{"text", "x", "y", "size", "rot", "at"}`, `{"circle": [x, y, w, h], "at"}`, `{"arrow": [x1, y1, x2, y2], "at"}`, `{"underline": [x, y, w], "at"}` |

On footage, chrome is rendered once as a transparent PNG and fades in at 0.15 s. Keep marks static: if the footage
moves or scrolls, a fixed circle misses its target.

## Privacy
Before a screen recording or desk shot goes in, look at frames from its whole range. Blur or crop names, serial
numbers, account emails, notification text, file paths and screen reflections. Make the masked copy once as
`<project>/assets/video/<name>.mp4` (ffmpeg `boxblur` on the region) and use it as `"src": "@<name>.mp4"`. Crop
settings windows to the rows the voice talks about (`crop`), and start `in` after the window has loaded.
