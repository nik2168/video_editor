---
name: launch-film-video
description: >
  Build a product-launch-film style video in HyperFrames: the ElevenLabs "ElevenAgents" look, with paper
  backgrounds, a blurred brand gradient, iridescent orbs linked by thin lines, and white cards and black pills that
  morph into each other under one camera, plus dense UI sound design. Also recreate the style of any reference video
  the user supplies ("make it exactly like ref_video.mp4"). Use it for the matching thumbnails too.
  Triggers:
  - "launch film", "launch video style"
  - "like the reference video", "recreate this ref", "same style as sonnet-5-5-launch"
  - "same sound effects / bg music as the reference"
  - thumbnails "in the same new theme"
---

# Launch-film video

**Worked example:** `~/Documents/video_editor/src/hyperframes/videos/sonnet-5-5-launch`. It's square 1080×1080, 39 s, built on the user's own voice memo. Its thumbnails are in `src/hyperframes/thumbnails/sonnet-5-5-launch/`.

**Style source:** `~/Documents/video_editor/ref_video.mp4`, ElevenLabs "ElevenAgents" (720×720, 60 s, narrated).

The templates in `templates/` are that project's files. Copy them and replace the content; don't start from blank.

**Load first:** `/hyperframes` (+ `/hyperframes-core` rules), and `/hyperframes-audio` for the carve. Pin `hyperframes@0.8.92` in `package.json` like the other projects.

## 0. Intake (reference given)

1. Run `scripts/analyze-ref.sh <ref.mp4> <scratch>/ref` and read what it writes:
   - the 1 fps and 2 fps sheets
   - `transcript.json`: is there a narrator, and what does each line say?
   - `profile.txt`: voice f0, voice-vs-bed balance, bed band balance, beat strength, SFX density
2. Pull full-resolution frames at 8–9 key times (`ffmpeg -ss t -frames:v 1 -vf scale=480:480`) for type sizes, radii and shadows.
3. Ask exactly three questions in one AskUserQuestion call:
   - **Voice:** their existing memo, a new script they record, or local Kokoro TTS (`am_michael` is the deep male narrator).
   - **Aspect:** their usual 1080×1920 Short, or the reference's aspect.
   - **Palette:** the reference's own palette, or its motion language recoloured to the subject's brand.

   Last time (2026-09-30) they chose: own memo, square like the reference, brand colours.
4. Never reuse the reference's own music, SFX, logos or wording. Copyright and Content ID rule it out. Match the *kind* instead (§5).

## 1. Scene library (reference timings in brackets)

Map one beat per spoken clause. A 37 s memo fits about 12 of the reference's 24 beats; drop the beats with no matching content. Anchor beats on word times from the transcript. At phrase starts, use `silencedetect` onsets of the tight wav instead, because Whisper is about 0.3 s early after pauses.

| # | Beat (ref t) | Look | Template | Good for |
|---|---|---|---|---|
| 1 | Logo on gradient (0–2.9) | The mark blurs in at centre, then slides left as the wordmark resolves letter by letter (blur 12→0, x 14→0, stagger 0.034). It blurs out left to right. | `open.html` `#o-grad #o-lock` | product name |
| 2 | Tunnel pill → code card (2.9–4.8) | Dark stage, glass square with 4 perspective lines to the corners. A glowing pill with flickering letters opens (clip-path) into a full-width white code card over a blurred brand band. Lines type with a block caret. | `open.html` `#o-dark #o-card` | model id, API call, CLI |
| 3 | Linked orbs (5–7.5) | A translucent ring and a glass square with a glyph (≈, vs, +). Two orbs linked to it by tangent lines with dots, with labels. Then a big/small vertical pair joined by one line. | `open.html` `#o-orb-* #o-links #o-vlink` | A vs B, release dates |
| 4 | Lens merge (7.5–8.5) | Two big orbs collide; their lens-shaped overlap glows white. The lens grows until it covers the frame, and it's paper underneath. Typed text shows inside the lens first. | `open.html` `#o-lens*` | dark act → paper act |
| 5 | Big typed line → prompt pill (8.5–10) | A 110 px line types with a brand-coloured tail on the newest letters and a bar cursor. It shrinks (scale ≈ 0.27, origin left) into a white pill with a black ↑ send button, keeps typing, and the send presses. | `open.html` `#o-big #o-pbg #o-send` | the headline claim |
| 6 | Pill → "⚑ Start" node (10–12) | The pill ends as a chip. The camera zooms 1.45 on the chip, then zooms out while a line draws down, and follows the line. | `data.html` `#d-aa*` | source or topic node |
| 7 | Tests-passed scale (16–19) | A vertical line with dotted rows. A left counter "Label: N" counts up while its colour shifts; the active dot gets a ring; a bracket shows the delta. | `data.html` `#d-count #d-row-* #d-brk` | scores, checklists |
| 8 | Channel fan-out (19–21.5) | The line branches into 3–5 round white buttons with the real icons. Each rings as it's named; losers dim to 0.5. | `data.html` `.btn .bring .bscore` | comparing products |
| 9 | Start tree + black pills (12–16) | A chip branches into 3 chips that emerge from brand-tinted glass into white. The line continues to a black hero pill. | `data.html` `#d-tb .tchip #d-pill` | "beat all three", winner |
| 10 | Area chart (27–29.5) | A full-bleed soft area with dashed guides and ringed, labelled points. The camera pans along it, and the hero point is brand-coloured. | `data.html` `#d-chart .pt .plbl #d-half` | prices, trends |
| 11 | Bubble cluster (24–27) | Circle **area** ∝ value. The hero bubble is white and the others are brand colours. They pop away (scale 0.2 + blur + fade). | `data.html` `.bub #d-fifth` | price ratios, categories |
| 12 | Gradient chat → frosted phone (21.5–24) | The gradient sweeps in, a pill types the message, and it grows into a frosted card (backdrop-filter) with header icons and an input bar that types a reply. | `close.html` `#c-pill #c-phone` | the CTA question |
| 13 | Bars → logo end card (55–60) | Two tall gradient bars slide in and squeeze into the mark. Then the lockup, a tagline whose letters fade in with the brand tail, and a small black CTA pill. | `close.html` `#c-bar* #c-lock #c-cta` | close |

Reference beats not built yet (build them when the content fits):
- a stack of toggle cards (guardrails, settings)
- a certification badge grid
- a black cloud-lock circle over a radial line pattern
- a wireframe globe with a lock and orbiting dots (on the gradient)
- an A/B split where a line carries an orb into two variants with labels
- "belt" circles joined by tangents that fill into a pill ("Implement your strategy")
- an orb inside dotted orbital ellipses (atom)

## 2. Design system

- **Paper** `#F3F0EE`, **ink** `#141413`, **lines** `#D3CDC8` at 2 px (1080 canvas), drawn on with `pathLength="1"` + dashoffset.
- **Brand gradient field:** a linear base plus 3–4 blobs with `filter: blur(110px)` drifting slowly.
  - Claude: base `#e7a284 → #cf7050 → #a24f33 → #6a2d1c`
  - blobs: peach `#f6c7ae`, cream `#f3dccb`, deep `#5a2618`, clay `#c25e3d`
- **Dark stage:** `radial-gradient(60% 60% at 50% 50%, #221915, #0e0d0c 72%)`.
- **Orbs:**
  - A circle with `overflow:hidden` holding a `.in` box at 150% with 4 blurred blobs (blur ≈ 9% of diameter).
  - Shade layer: a white highlight at 34%/28% and an inner dark rim.
  - Rotate `.in` slowly for the swirl.
  - Build them at base size 660 and place with x/y/scale around the centre (`left/top: -330px`).
  - Palettes:
    - Sonnet: cream `#fbf2e8`, peach `#f2b79a`, clay `#d97757`, sand `#e9c9a8`
    - Opus: `#f6ab80`, `#c9532e`, `#f3c28f`, `#e8703f`
- **Type:** Inter only (pre-bundled 400/700/900).
  - Wordmark: **bold name** + regular rest ("**Claude** Sonnet 5.5"), 72–76 px.
  - UI text 18–32 px, chips 26 px, big line 110 px, scores 44 px bold.
- **Cards:** white, 18–20 px radius, `drop-shadow(0 10px 22px rgba(90,55,35,.09))` on a wrapper (a shadow on the clipped element itself gets clipped).
- **Black pills:** `#0b0b0b`, 22–24 px radius, icon on the left, brand-light accent `#f2b79a` for the number.
- **Source labels:** bottom-centre, 18 px, `#5a5450`, one per data scene. Label vendor numbers as their claim (e.g. "Anthropic's reported scores").
- **Contrast-safe colours:**
  - Brand text on paper: `#C4633F` (not `#D97757`).
  - White wordmark on a gradient: add `text-shadow: 0 2px 22px rgba(92,34,16,.45)`.
- **Real marks:** the brand starburst svg (recolour white with `filter: brightness(0) invert(1)`) and Anthropic's model icons.
  - The icons are rounded squares on near-white. Put them in white tiles with a `box-shadow: 0 0 0 1.5px rgba(20,20,19,.1)` edge and the `img` at 108% width with a −4% margin.
  - Use 284 px versions for thumbnails.

## 3. Build

1. Scaffold `src/hyperframes/videos/<slug>/` by copying `package.json`, `hyperframes.json`, `AGENTS.md` and `CLAUDE.md` from a sibling project (the pin stays at 0.8.92). Write `meta.json`. Copy the voice wavs, transcript, logos and SFX.
2. Copy `templates/video/index.html`, `compositions/*.html` and `BRIEF.md`, then replace texts, numbers, icons and timings.
   - `index.html`: root sized to the chosen aspect; `data-resolution` is `square` or `portrait`.
   - Three sub-compositions:
     - `open` (dark act + lens + paper type)
     - `data` (one camera over a large paper world)
     - `close` (gradient chat + end card)
   - Each keeps a local-time helper `T(g) = g − offset`, so cues read in global seconds.
   - For 9:16, re-lay the world vertically and keep the Shorts safe zones (nothing important below y ≈ 1500 or in the right icon column).
3. **Continuity:** the last frame of a composition equals the first frame of the next: same box, same clip, same shadow. That's what makes cuts read as morphs; the reference has one hard cut in 60 s.
4. **Camera:** a world `div` with `transform-origin: 0 0`, positioned by `cam(z, cx, cy) = { x: W/2 − cx·z, y: H/2 − cy·z, scale: z }`.

## 4. Gotchas (all hit on sonnet-5-5-launch)

- **clip-path morphs:** always use `fromTo` with identically shaped strings, e.g. `inset(a b c d round r)` on both sides. Chrome serialises the computed start in short form (`inset(0px 255px round 95px)`), and GSAP then pairs the numbers wrong: a round bubble started as a sharp rectangle.
- **A second `fromTo` on the same element needs `immediateRender: false`.** Otherwise its "from" is applied at build time. `check` then shows `gsap_repeated_fromto_without_baseline`, or 1:1 contrast because the lens clip painted white behind the logo.
- **No layout reads in compositions that start later.** `getBoundingClientRect` and `getTotalLength` can return 0 while the clip is hidden. Instead:
  - measure text with canvas `measureText` (subtract letter-spacing × chars)
  - precompute path-length fractions offline and set `pathLength="1"`
- **Flex drops the space** between a text node and a following `<span>`. Write `&nbsp;`.
- **In a camera world wider than the frame, `right:` counts from the world's right edge.** Anchor with `left`, or use right = worldW − x.
- **Paint order = DOM order.** Text that shrinks into a pill must come after the pill background.
- **Frame-0 state belongs in CSS or a `gsap.set` at load.** A timeline built in `document.fonts.ready` is fine after that.
- **Expected `check` warnings (leave them):**
  - `escaped_container #d-cam` (the camera world)
  - `container_overflow div.ico` (the icon crop)
  - `duplicate_media_discovery_risk` (the same icon used 3×)
- **`carve.mjs` needs `--core <a project with node_modules/@hyperframes/core>`**, e.g. `../opus-5-5-short`.
- **Hand-offs:** check them at 10 fps (`ffmpeg -ss t -t 0.8 -vf fps=10`). Typing must not start before its pill has opened around the text.

## 5. Audio ("same kind" as the reference)

- **Voice:** the user's clean wav with the house fx chain. Copy the `vo` element from `templates/video/index.html`.
- **Music:**
  1. Run `scripts/match-music.py <ref>/resid.wav <seconds> <scratch>/music`. It fetches incompetech's CC BY catalog, downloads candidates and scores their band balance and beat strength against the reference bed.
  2. Prefer the end-aligned offset, so the track's own ending lands under the end card.
  3. Trim: `ffmpeg -ss <off> -t <dur> -i track.mp3 -ar 48000 -ac 2 -af "afade=t=in:d=0.04,afade=t=out:st=<dur-0.8>:d=0.8,loudnorm=I=-24:TP=-3:LRA=11" assets/music/<name>-bed.wav`
  4. Keep the original mp3 next to the bed.
  5. Credit it in the upload kit: `"<Title>" by Kevin MacLeod (incompetech.com)`, CC BY 4.0 with its link.
  6. Example pick: "Impact Andante" at 126.3 s.
- **Carve:**
  1. Run `node ~/.claude/skills/hyperframes-audio/scripts/carve.mjs --comp index.html --bed music --voice vo --strength 0.5 --core ../opus-5-5-short`.
  2. Then **drop the level lane** (the `fx.<gain-node>.gain` lane) and keep the EQ dips. That's the user's standing preference.
  3. Insert `{"type":"lowshelf","params":{"frequency":90,"gain":5}}` first in the music chain and set `data-volume` 1.26.
  4. Result: bed + SFX sit about 5 dB under the voice. The reference sits about level, and the house mix is 12 dB under.
- **SFX:** about one cue per visual event, like the reference.
  1. Copy `scripts/build-sfx.py` into `<project>/assets/sfx/`, together with the Pixabay files from `~/.claude/skills/media-use/audio/assets/sfx/` and the house `pop-*.wav`, `bubble.wav` and `tick.wav`.
  2. Rewrite its cue list from the composition timings:
     - a swish per morph
     - a glass-tick or bloop per chip, row or button
     - a key-soft per typed character (skip spaces)
     - `tick-up` under counters
     - `rise`/`fall` under line and curve draws
     - `sub-hit` on hero reveals
     - `air-swell` into the lens and gradient sweeps
     - `impact-bass-1` at ≤ −20 dB (it's huge)
  3. Run it with `tools/.venv-enhance/bin/python`. The stem should land around −22 LUFS with a peak ≤ −4 dBFS.
  4. Place it as one `<audio id="sfx" data-volume="0.85">`.
- **Master:** render, then `tools/master-loudness.sh <premaster> output/<slug>/<slug>.mp4` (−14 LUFS). Move the premaster to `output/<slug>/archive/`.

## 6. Verify

1. `npx hyperframes check` passes (only the expected warnings; zero contrast failures).
2. `snapshot --no-end --at <scene midpoints>` → tile with ffmpeg and look.
3. Render (about 65 s for 39 s of video).
4. Run `scripts/check-render.sh <render> <ref> <scratch>/check <ref_t:our_t>…`:
   - `pairs.png`: side by side for every mapped beat
   - 2 fps sheets
   - `profile.txt`: compare voice-minus-bed, bands and SFX density with the reference's `profile.txt`
5. Look at every composition hand-off at 10 fps.

## 7. Thumbnails in the same theme (4 × 1080×1920 PNG)

`templates/thumbnails/*.html` are standalone pages, each lifted from one scene:
- `l1` dark orb stage (A ≈ B, scores, glowing white pill)
- `l2` price bubbles on paper (+ black "⅕" pill)
- `l3` source chip → fan-out with icons and scores (+ black claim pill)
- `l4` brand gradient behind a paper card with the typed claim, and the tree → black hero pill

Every one keeps the header: mark + brand name at 72 px, and the product name at 176 px (bold name + regular version in a brand colour + bar cursor).

Steps:
1. Copy each page to `src/hyperframes/thumbnails/<slug>/lN-<idea>/index.html`, with `hyperframes.json` and `assets/` (the 284 px `hi-*.png` icons, marks).
2. Change the words. Each thumbnail gets different words and a different layout; keep the content above y ≈ 1500.
3. `npx hyperframes snapshot -o snapshots --no-end --at 0.5`, then copy `snapshots/frame-00-at-0.5s.png` to `output/<slug>/thumbnail-N-<idea>.png`.

The user wants PNG and vertical only. Launch-theme videos get launch-theme thumbnails, not the dark #0d1117 style.

## 8. Deliverables

- `output/<slug>/<slug>.mp4`
- `<slug>.upload.txt`: plain text with `====` headers, never JSON; adapt the previous kit and swap in the music credit
- the 4 thumbnails
- `archive/` with the premaster

Then add a README table row, update memory, and write `BRIEF.md` (scene map, palette, facts, audio) in the project.
