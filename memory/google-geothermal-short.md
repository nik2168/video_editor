---
name: google-geothermal-short
description: "2026-10-31 explainatory-motion Short on Google×Fervo geothermal; v1 (flat SVG) rated 40% → v2 rebuilt with real-asset 3D sets (map/block/globe/plant), safe zone, fixed voice pumping"
metadata:
  node_type: memory
  type: project
  originSessionId: 3fb34e94-6e76-41ef-8f5f-a4650a985ba2
  modified: 2026-10-31T04:25:01.026Z
---

2026-10-31: the user picked a viral-script topic over that day's news ("no need to be trending"). Their own wording was used verbatim, including "vapour state" and "Now You … my house", after I had flagged them.

**v1** (`output/google-geothermal/`): flat SVG drill/loop/earth sets. The user rated it **40% of jensen-myth-v2**. Their complaints:
- not creative
- no real Fervo logo, no map of the real place
- text in the Shorts UI zones
- the bobblehead cut took shoulder and neck
- bass hits ducked the voiceover

**v2** (`src/hyperframes/videos/google-geothermal-v2`, `output/google-geothermal-v2/`), 84.8 s. The kit now has these real-asset 3D sets:
- **map:** EOX Sentinel-2 satellite zoom via `maptiles.py`, a lifted Nevada slab, a pin with a Google+Fervo flag, and a Utah pin.
- **block:** a 3D ground cuboid with a satellite top, a strata front, real rig cutouts, a U-well, tape, thermometer, cracks, flows, cool-down and a toy house.
- **globe:** the Apollo 17 Earth with a quarter cutaway.
- **plant:** the real turbine, data-center card, pipes and bolt.
- Plus: the turntable `heat` option for the red-hot stove, podium `logos`, and a SAFE text box (70, 260, 900, 1400) enforced by `assemble.py`.

**Audio:** `sound.py` keeps the voice off the bed's compressor. The fx duck, the bed gets a low cut under speech, and bed peaks are limited to the headroom the voice leaves. `qa.py` has a voice-steadiness check: v1 had 55 dipping windows, v2 has 0.

**Rig:** made from the uncropped `Pichai-Schinas meeting (2023).jpg` with a hand `--poly` (in rig.py usage via memory: 600,120 1400,120 1400,690 1285,725 1205,840 1150,930 1080,985 1062,1045 948,1045 930,990 850,950 790,880 735,795 640,765 600,700, pivot 1005,1040).

**Why:** the user's bar for this style is ≥95% of Jensen-v2: real photographic props in 3D depth in every scene.

**How to apply:** build scenes from real photos (Commons) and real map tiles, and check every frame's text against SAFE.
- Exception: a mechanism explanation (a process loop like the ORC plant) reads better as a clean flat diagram than as stitched photos. The user picked v1's diagram over v2's photo version.
- Don't paste a photo card where it doesn't belong (the data-center photo was rejected twice).

Related: [[explainatory-motion-skill]], [[jensen-myth-short]]

**v3** (2026-10-31, `output/google-geothermal-v3/google-geothermal-v3.mp4`, 71.8 s):
- The user's verdict on v2: the plant scene (turbine photo, data-center photo) looked bad. v1's flat ORC `loop` diagram explained it better, so it's restored to the kit, scaled into SAFE. The `plant` set was deleted. v2's globe is kept.
- Voice: switched to **nikhils-personal-voice**, the user's own voice used for the long-forms. personal_bold_voice is the "short" voice they don't want here.
- Sound: real recorded foley via Openverse (library in src/assets/sfx-library) + the real-sfx skill (.claude/skills/real-sfx), mixed through sound.py's `real_fx`.
- earshot: the install (src/tools/earshot) was blocked by the auto-mode classifier as external code. It needs the user's permission before `earshot critique` can join QA.

**Upload kit (2026-10-31):** `output/google-geothermal-v3/google-geothermal-v3.upload.txt` + thumbnails in the Jensen #4 layout.
- `thumbnail-1-unlimited-energy.png` (RECOMMENDED): Pichai close-up on a lava glow, red UNLIMITED / ENERGY LOOPHOLE / gold 396 MEGAWATTS tag.
- `thumbnail-2-200c.png`: the same design with a 200°C UNDERGROUND tag.
- Source: src/hyperframes/thumbnails/google-geothermal-v3/thumb.html. `?tag=` swaps the tag text. The cutout is made with `hyperframes remove-background`, run from a video project dir.
- Listed in the playground Uploads tab. Not uploaded yet.

**Long-form (2026-11-02):** the user wants a full ~10 min video on the topic. The reference is Cleo Abram's "What If You Just Keep Digging?" (N0-ZZ9pLyWw, 10:29, 13.6M views). It's saved in `input/google-geothermal-long/ref/`: video.mp4 (1080p), intro.mp4 (0:00–1:05), video.jpg, video.description, video.info.json, en/en-orig vtt captions, and meta.md. The video has no tags. **Plan approved 2026-11-02** (~/.claude/plans/lets-plan-to-work-nifty-neumann.md):
- **Look:** copy the ref's flat 2D cutaway theme and components "precisely".
- **Script:** the ref's natural question-chapter storytelling.
- **Angle:** NOT the dig journey. It's Google powering data centers + what geothermal is + how efficient it is + how much the world already uses.
- **Intro:** the CODE; dark intro after the cold open.
- **Audio and assets:** soft calm music bed; 2D first, with real evidence cut in.
- **Voice (user, 2026-11-02): Russell**, the phonon preset `output/phonon-test/voices/Russell.wav`, NOT nikhils-personal-voice. Use the ollama API: POST localhost:11434/v1/audio/speech {model:"phonon:40m-en", voice:"Russell"}, 24 kHz. Measured 217 wpm raw (74 words in 20.5 s). Never denoise phonon output (see [[ref-style-gps-short]]).
- **Build:** a new reusable kit `src/hyperframes/kits/cutaway/` registered into story.js; the pipeline is copied from last-real-programmers/build.
- **Paths:** slug `google-geothermal-long`; style spec in `input/google-geothermal-long/style.md`.

**2026-11-17:** all local files DELETED permanently (output, video project, thumbnails, Trash copies). Video lives on YouTube only; do not rebuild from local.
