---
name: rushborn-channel
description: "User's second YouTube channel (ex-\"Mercy Nik\" @mercynik2019, 13.3K subs) rebranded 2026-09-29 as Rushborn — broad gaming, English, bold look; brand tokens + kit location"
metadata:
  node_type: memory
  type: project
  originSessionId: 8f6ee2e5-32d6-4659-86d4-113b70846156
  modified: 2026-11-03T15:36:28.759Z
---

- **The channel:** youtube.com/@mercynik2019 (channel ID `UCOkWDVzqwzbmX3IguQhptrw`). It was "Mercy Nik": 13.3K subs, 328 videos, mostly Free Fire solo-vs-squad gameplay, with nothing uploaded for about 2 years.
- **The revival (2026-09-29):** it becomes **Rushborn** (`@rushborn`, tagline "Born to rush").
  - Content: **broad gaming**, meaning any game.
  - Audience: **English/global**.
  - Look: **bold and aggressive**.
  - This audience is separate from the Code Nik tech channel [[youtube-hyperframes-workflow]]. Don't carry over Code Nik's teacher tone or its B&W style.
- **Name picks:** the user wanted a fresh single word with no "Mercy" or "Nik".
  - The runner-up names were Respawner, Killfeed and Firefight.
  - The handle check used a curl of `youtube.com/@x`: 404 means no public channel.
- **Brand choice:** the user picked **A · Slash R**, a custom angular R.
  - The R is sliced by 3 horizontal cuts, and each slice trails a gradient streak to the left.
  - Accent: **Ice `#1FD1FF`** on bg `#0B0B0E`, graphite `#16161B`, white `#F4F4F5`, muted `#8A8A96`.
  - Wordmark: Kanit Black Italic, "RUSH" in white and "BORN" in the accent. Secondary type: Barlow Condensed.
  - They **dropped "formerly mercy nik"** from the banner.
- **Source:** `src/hyperframes/branding/rushborn/`.
  - `build.mjs` holds the marks and `FINAL`. `--concepts` renders all three concepts.
  - `concepts.mjs` builds the round-1 sheet.
  - `export.sh` renders and copies the kit to `output/rushborn-brand/`: avatar 800, banner 2560×1440 png/jpg, watermark 150, `mark.svg`, and `rushborn-channel.txt`.

- **Channel intro (2026-09-29):** `src/hyperframes/videos/rushborn-intro/` renders to `output/rushborn-intro/rushborn-intro.mp4`: 1920×1080, 60 fps, **4.2 s, R mark only**.
  - v1 (5 s, with the wordmark, HUD and exit) is in `archive/`.
  - The user said the first 1.7 s was good and wanted: no full name, a one-mark intro, glow, then subtle shimmer, then an eased MKBHD-style zoom out.
  - They also flagged that the same SFX repeating felt bad. **Rule: one sound per moment, never repeat a cue.**
  - v2 sequence:
    1. Slices crash in.
    2. Impact at 0.64 s: flash, hitmarker, RGB split, shake, flare.
    3. Steel glint at 1.0 s.
    4. Ice glow power-up at 1.6 s.
    5. Soft sheen plus 3 corner star glints at 2.2 s.
    6. Eased pull-back at 2.55 s (`power3.inOut`, scale 1.07 → 0.6), black at 3.95 s.
  - The SFX are one stem from `sfx/build-sfx.mjs`: riser + reversed whoosh, one composite impact, sparkle, a drone bed whose filter opens on the glow, an A-add9 power-up swell, one bell, and a low "whoom" on the pull-back. Its `BEATS` must mirror the constants in `index.html`.
  - Master with `src/tools/master-loudness.sh`, which gives −14 LUFS / −1 dBTP. The stem needs the tanh 1.7 soft clip for true-peak headroom.

- **2026-11-03 rebrand:** new logo = flat cartoon guy (afro, blue tee #4278CD), source `src/assets/branding/rushborn/logo/talking_guy_blue.png` (opaque white bg; cut-out in `banner-v2/assets/guy.png`). Channel now meant for gaming + tech + history. Clean light banner `banner-v2/` (off-white, RUSH ink + BORN blue, upright Kanit 900, guy popping out of pale-blue circle, no tagline per user) → `output/rushborn-brand/banner-v2.{png,jpg}`. User floated renaming to "NIK Gaming" but kept Rushborn for now.

- **2026-11-12 renamed to Tropical Nik** (Studio rename done by user; handle TBD, @tropicalnik was free). New banner = clean off-white + Three.js props (melon + feather from feather-melon-v2 props.js, moon rock, procedural coconut palm, NASA astronaut), Kanit 900 "TROPICAL" ink + "NIK" teal #14B8A6 (`?blue` = #4278CD), tagline "WEIRD QUESTIONS. REAL PHYSICS."; source `src/assets/branding/tropical-nik/banner/` (snapshot --browser-gpu), out `output/tropical-nik-brand/` (banner png/jpg, desktop/phone crops, channel.txt description). Old `branding/rushborn/` kept (video builds reference it).
- **11-12 v2 banner direction (user):** no melon/feather/palm; Hollywood-style sign "TROPICAL" white + "NIK" true blue #1D4ED8 (not sky blue) on a mountain, garden from user models (~/Downloads/banner_models: picnic table, trestle table, chair, herb pot, farmer, palm sapling, guard's van) + pines/trees. Source `src/assets/branding/tropical-nik/hills/` (Three.js, `data-look` day|golden|diorama); v1–v8 outputs and the first props banner deleted 11-13 (Trash).
- **11-12 later, user-approved direction = v9** (`output/tropical-nik-brand/hills-v9.{png,jpg}` + `-desktop`/`-phone` crops; `data-look="dusk"`): cold dark evening, moonlit cloud sky, side + ground fog, ALL-WHITE matte sheet-metal letters with a SMALL glow (user rejected wide bloom; wants light landing on grass/supports), all pines, 640k thin wind-combed grass blades, hand-built weathered fence, lantern on picnic table, British Shorthair cat (cat-horror model, natural grey) front-centre with ears touching "CA" and eyes inside the phone/desktop strip. Tulips/path/bushes removed (user wants the lawn clean). scene.v8.js = previous state.

**Why:** they want to revive the dormant gaming channel with a new identity while keeping its subscribers.

**How to apply:** lane under test since 2026-10-06, see [[second-channel-lane-test]]; handle is actually @itsrushborn. For Rushborn videos and thumbnails, reuse the mark and tokens from `build.mjs`. Confirm whether the user has actually switched the name and handle in Studio before assuming `@rushborn` is live.

**2026-11-17:** local files deleted permanently (output/tropical-nik-brand, otis-brand, paper-icons, nvidia-ceo-exit). Only on YouTube/channel; comet logo regenerable via kits/paper/logo/make_comet.py.
