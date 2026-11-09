# Edit: shot lists, sets, camera, type

Videos are built **only** from shot lists, rendered by the kit at `src/hyperframes/kits/explainatory-motion/`:

| File | What it is |
|---|---|
| `assemble.py` | shot lists → sub-compositions, `index.html` and `events.json` |
| `em.js` | the runtime |
| `em.css` | the look |
| `sound.py` | the bed, foley and master |
| `align.py` | word times |
| `rig.py` | bobblehead rigs |
| `new.py` | scaffolds a project |
| `textures.py` | regenerates textures |

**Never hand-edit `compositions/` or `index.html`**: edit the shot list and re-run `assemble.py`. A new move goes
into the kit (see "Adding to the kit"), not into a video folder.

## 1. Project files
```
src/hyperframes/videos/<slug>/
  build/em.json             {"title", "aspect": "v"|"h", "voice": "assets/voice/vo-pro.wav", "lead": 0.07, "tail": 0.7,
                             "subjects": {"jensen": {"rig": "assets/img/rigs/jensen", "portrait": "assets/img/j2024.png"}}}
  build/words.json          align.py output (the cue vocabulary)
  build/word_fix.json       {"<word index>": seconds} hand-pinned starts
  build/sound.json          optional sound overrides (sound.md)
  build/shotlists/NN-name.json   {"title": "...", "scenes": [scene, ...]}; one file = one section/chapter, in filename order
  assets/img/em/            kit textures + PD money props (new.py copies them)
  assets/img/rigs/<name>/   rig.py output
```

## 2. A scene
```json
{"cue": "got rich", "set": "frame", "opts": {...},
 "cam": [["rush-in", 0], ["push", 0.72], ["pull-back", "to|-0.04"]],
 "text": [{"at": "got", "words": "GOT RICH", "fx": "rise", "slot": "top", "size": 118}],
 "props": [{"img": "assets/img/logo.svg", "at": "nvidia", "fx": "pop", "x": 310, "y": 410, "w": 460}],
 "overlays": [{"type": "sign", "at": "that's|-0.17", "lines": [...], "slam": {"at": "wrong", "word": "WRONG"}}],
 "reveal": {"at": "wrong", "from": "that's|-0.17"},
 "music": [["low", "so|-0.2"], ["boost", "tell"]],
 "shake": [["200", 18, 0.4]],
 "exit": "whip-out l"}
```

**Time specs** (`cue`, `at`, `until`, `out`, `from`, `to`, …) can be:
- a **spoken phrase**, matched in `words.json` and searched forward from the scene's cue (use the transcript's
  tokens: `"194"`, `"ai"`, `"that's"`)
- a **number**, in seconds after the scene start
- `"end"`
- `"phrase|+0.2"` or `"end|-0.3"`, as an offset

A scene starts `lead` (0.07 s) before its cue word. The first scene is `"cue": 0`. A scene lasts until the next one.

## 3. Type
- **fx:**
  - `rise`: whole words flip up and un-blur, each on its own spoken word.
  - `drop`: letters fall in one by one across the spoken word.
  - `slam`: scales in from 2.7× with a blur and a shake (one word, on its beat).
  - `count`: `{"from", "to", "until", "prefix", "suffix", "fmt": "int|comma|d1", "ease", "color"}` counts up
    between `at` and `until`.
- **Colour markup** in `words`: `*gold*`, `!red!`, `+green+`. Wrap several words: `"+DATA CENTERS+"`. Default
  colour is light grey with an extruded bevel.
- **Word timing:** each display word is matched to the next spoken word with the same letters. Numbers and
  symbols that don't match (`$16B`) step 0.14 s on. Force times with `"times": ["of", "every", "dollar"]`.
- **Placement:**
  - `slot` is one of `top`, `top2`, `head`, `mid`, `bottom`, `bottom2`, `low`, or a set-specific slot. Or give
    `x`/`y`/`w` (and `align`) explicitly.
  - `size` is in 9:16 px; 16:9 scales it × 0.8.
  - `screen: true` pins text to the frame (it doesn't move with the camera). Use it for headlines that must stay
    put through a camera move.
  - `out` fades the line out (0.18 s), so the next line can take the slot.
- **Depth (z)**, front to back:

| z | What |
|---|---|
| 190 | the phone |
| 150 | the sign |
| 120 | frame-scene text (over the money tunnel) |
| 90 | default text, in front of set objects |
| 60 | props |
| 0 | the subject |
| −150 | the `head` slot, *behind* the bobblehead (the ref's best trick: "STEVE JOBS" tucked behind his big head) |
| −420 to −1400 | walls and backgrounds |

**Slot layouts:**
- **9:16:** centred lines above and below the subject.
- **16:9:**
  - `stage`, `turntable` and `split` use a **left-aligned column** (x 90, w 1000), with the subject on the right.
  - `frame`, `cards`, `bars`, `timeline` and `stack` use **full-width centred** lines.
- `stack` adds the slots `left-top`, `left-under`, `right-top`, `right-label` and `mult`.

## 4. Sets (`set` + `opts`)
| Set | opts | What it gives you |
|---|---|---|
| `stage` | `subject`, `wall` (blue / crimson / teal / violet / gold), `logo` (podium), `podium`, `head` (1.42), `bob` [[phrase, amp]], `tilt` [[from, to, deg]], `nod` [phrases], `boing` | Studio wall and floor, hanging lamp + light cone, the bobblehead (head on a spring), shadow, keynote podium. Default camera: dolly-in (blurred at t=0), then push. |
| `frame` | `portrait`/`subject`, `bg` (velvet), `word` {text, at, ribbon_at, logo}, `tunnel` {at, img, pulse} | Gilded frame on velvet, shine sweep. Letters drop onto the portrait, then a red ribbon sweeps in with the logo. The money tunnel flies in on `tunnel.at` as the camera pulls back. Default camera: rush-in, push, pull-back. |
| `turntable` | `img`, `ratio` | A product cutout spinning on a neon grid with an RGB glow. Default camera: whip-in, drift. |
| `stack` | `bg` (image or "none"), `brick` (cash / solid), `left` {n, img}, `right` {n, from, to}, `mult` {text, at, count_from} | Cash-brick piles in a dim room. The right tower stacks one brick per beat between `from` and `to`. `mult` flashes the bricks 1..n, then stamps the multiplier with a shake. Default camera: fly-in, truck, crane with the stack, orbit out, orbit wide. |
| `split` | `img`, `ratio`, `pct`, `in`, `scan` {at, until}, `cut_at`, `tear_at`, `label` {text, at} | An object (a $1 bill) flips in. A scan line tints it up to `pct`%, a dashed cut appears, and the remainder tears off and falls. Default camera: whip-in, drift. |
| `cards` | `items` [{img, at, w, x, y, z, rot, hl: [{x, y, w, h, at} in %]}] | Real screenshots or posts floating at depth. The camera flies to each card on its `at`, and a highlighter wipes over the phrase. Use for evidence in long-form. |
| `bars` | `items` [{label, v, value, at, c: [top, bottom]}], `max_h` | A 3D bar chart, each bar rising on its cue with a value tag. |
| `timeline` | `items` [{year, label, at, img}], `gap` | A glowing rail; the camera trucks to each year on its cue. |
| `map` | `name` (from `maptiles.py`), `zoom` [[at, level]...] (level +1 = 4× closer), `tilt`, `states` [{name, at, lift, out, color}], `pin` {at, flag_at, logos}, `pins` [{name, at, logos, flag_side}], `scribble` {at, r} | A real satellite zoom (Sentinel-2 cloudless, EOX, CC BY 4.0) on a tilted 3D plane in a star field. A state outline draws, rises as a slab and fades before the dive; a pin drops with a logo flag; a red scribble circles the spot. Levels are resized every frame, never scaled, so deep zooms stay sharp. (google-geothermal-v2) |
| `block` | `top`, `front`, `rig` (images), `a`/`b` {at, turn, until}, `wells_done`, `tape`, `thermo` {at, until, from, to}, `crack_at`, `cold_at`, `hot_at`, `oven_at`, `cool` {at, until}, `rigs_at`, `house` {at, until}, `top_y` | The hero diorama: a floating 3D cuboid of ground (satellite top = a match cut from `map`, rock-strata photo front and sides) with real drill-rig cutouts on top. Wells draw down and turn into a U, a measuring tape counts depth, a glass thermometer fills, cracks flash, blue/orange flows and a steam plume, an oven glow, a blue cool-down with rigs multiplying, a toy house. Orbit the camera to show the sides. |
| `globe` | `img` (Apollo 17), `open_at`, `labels` [[text, at] ×3], `tag` {text, at} | The real Earth on a slow yaw; its top-right quarter flies off to show crust / mantle / core with a pulsing core glow. |
| `plant` | `bg`, `turbine`, `dc`, `boil_at`, `spin_at`, `boom_at`, `loop_at`, `labels` | A binary (ORC) power plant from real photos: plant-photo backdrop, heat-exchanger box with glowing coils, glossy pipes with flows, the real turbine with a spinning blade blur, generator bolt, a data-center card whose LEDs light up. Use `"end|+1"` for cues a split scene doesn't reach. |
| `turntable` + `heat` {at, until} | | The object turns red-hot (filtered copy + bloom) between the two cues; used for the stove coil. |

**Backgrounds** (`bg` where a set takes one): `studio`, `velvet`, `neon`, an image path (a far, dimmed, blurred
photo plane with a floor), `radial-green` / `radial-blue` / `radial-red` / `radial-dark` (with rotating rays).

## 5. Overlays (on any set) and props
| Overlay | opts | |
|---|---|---|
| `sign` | `at` (drop), `lines` [{at, words, fx}], `slam` {at, word, cls} | A wood sign falls on ropes, bounces taut and swings like a pendulum. The slam word kicks it again, with a shake. |
| `phone` | `at`, `out`, `title`, `label`, `sub`, `rows` [[k, v, colour]], `counter` {at, until, to, from, mid: [phrase, value], prefix, suffix, fmt (comma/int/d1/d2), color}, `dof` | A bank-app phone rises in front. The balance counts (slow to `mid`, then fast), with a punch at the end. The set behind racks out of focus. |
| `rain` | `at`, `n`, `img` | Bills (or any image) fall through depth. |
| `question` | `at`, `out`, `x`, `y`, `size` | A gold "?" pops and wobbles. |
| `comments` | `at`, `type_at`, `text`, `chips` [{at, user, text}] | A comment box rises, a comment types itself, and reply chips pop. |

**Props:** `{"img", "at", "fx": "pop|drop|rise|fly-l|fly-r|spin", "x", "y", "z", "w", "rot", "out", "float", "spin"}`
places any cutout or logo in the world.

## 6. Camera legs (`cam`: `[leg, at, {params}]`)
| Leg | Does | Params |
|---|---|---|
| `dolly-in` | from far (z −950) to the set, power3.out | `z0`, `z`, `blur` (rack from a 28 px blur) |
| `rush-in` | the set rushes at the lens, power4.out | |
| `whip-in l\|r\|u\|d` | a whip pan into the scene | |
| `drop-in` | arrives from above (after a `rise-out`) | |
| `push` | slow push until the next leg | `z`, `ry`, `ease` |
| `drift` | slow 3D drift until the next leg | `z`, `ry`, `rx` |
| `pull-back` | reveals the surroundings | `z`, `rx` |
| `truck` | slides sideways | `x`, `z`, `ry` |
| `crane` | rises or tilts | `y`, `rx`, `dur` |
| `orbit` | swings around to show depth | `x`, `y`, `z`, `ry`, `rx`, `dur` |
| `fly` | goes to a pose (with `from`: starts there) | `x`, `y`, `z`, `rx`, `ry`, `dur` |
| `punch` | a quick push on a hit | `z` |
| `roll` | a slight Dutch tilt | `deg` |
| `exit` | the scene's last leg: `zoom-through`, `whip-out <dir>` or `rise-out` | |

Legs never overlap: each runs until the next one starts. Match exits to entrances: `whip-out l` → `whip-in r`,
`rise-out` → `drop-in`, `zoom-through` → `dolly-in`/`rush-in`. Motion blur comes from the root
(`data-motion-blur="on"`).

## 7. Pacing and the look
- **Something moves every frame.** A camera leg every 1–2 s in Shorts and every 2–3 s in long-form. No still frame
  over 2.5 s (Shorts) or 4 s (long), as measured by `qa.py`.
- **A new set every 3–6 s** (Shorts) or 4–10 s (long). Don't repeat the same set back to back unless the camera
  makes it feel new (stage → stage + phone is fine).
- **Every visible action has a sound.** `assemble.py` emits an event for each one, and `sound.py` maps them (`sound.md`).
- **The ref's grammar:**
  - blur-in dolly on frame 0
  - text tucked behind the head
  - per-letter drops on names and turn words
  - a pull-back into a prop ring
  - a hanging sign for the turn
  - a slam with a boom on the reveal
  - a counter that lands on the payoff
- Grain and vignette are on every scene. The vignette darkens the top a little, so light type reads on bright sets.

## 8. Assets
- **People:**
  1. Find a Commons photo with a clear face and shoulders (search the API with `filetype:bitmap`).
  2. `npx hyperframes remove-background photo.jpg -o cut.png`.
  3. Run `rig.py` (auto face detection; `--poly`/`--pivot` when the preview is wrong; the jensen polygon is in its
     header). OpenCV must stay `<5`.
- **Objects** (`remove-background` only does people): GrabCut with `opencv-python-headless<5`. Use the object's
  rectangle, then **fill the largest contour** so logos and holes stay solid (see `refs/README.md`).
- **Logos:** the SVG from Commons or the press kit, used as `<img>`.
- **Money props:** a PD $100 and $1 are in `assets/img/em/`.
- **Credits:** keep every source in `assets/img/CREDITS.md`, and paste them into the description.

## 9. Adding to the kit
A set needs:
1. a `set_<name>(ctx, o)` in `assemble.py`, registered in `SETS`, returning `(world_html, screen_html)` with both
   aspect layouts and its own slots
2. any new `data-fx` behaviour in `em.js` `FX`
3. its material in `em.css`
4. its events, mapped to sounds in `sound.py`
5. a row in the table above

Keep **one writer per transform**: closed-form drivers (`driver()`) own the head and sign transforms, and GSAP
owns everything else. Check with an example compile (`hyperframes check` 0 errors) in both aspects before using it
in a video.


## 10. The Shorts safe zone (9:16)
Text must sit inside `SAFE = (70, 260, 900, 1400)` (x0, y0, x1, y1): clear of the Shorts header, the right-hand
buttons and the bottom title. Every slot lives inside it, and `assemble.py` stops the build when a line's box, or its
estimated width (0.6 em a character), falls outside. Fix by lowering `size` or splitting the line. The comments box,
question mark, phone and sign were moved inside it too. World labels on the new sets go through `tag()`, which checks
the same box.
