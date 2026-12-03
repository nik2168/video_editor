---
name: feather-melon-v2-short
description: "2026-11-09 Rushborn Zack D-style Short \"Feather vs watermelon\" v2 (52.6 s, Mark voice, city + vacuum + Apollo 15 Moon); rendered, not uploaded; CC0 asset sources + gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: 475e70c9-26e9-442a-b882-dc28c06e3cae
  modified: 2026-11-09T10:12:18.076Z
---

v1 (`output/feather-melon/`, built on Haiku) was rated "3 % of expected": black void, flat wall, lecture captions.
v2 rebuilt to armor-bullets quality: project `src/hyperframes/videos/feather-melon-v2`, final
`output/feather-melon-v2/feather-melon-v2.mp4` (52.6 s, −14.1 LUFS, −1.6 dBTP) + sfx stem, 2 thumbs, upload kit.
Script approved by user (input/feather-melon-v2/script.txt); Mark clone via build/voice.py. Not uploaded.

**Structure:** frozen hook → roof → top-down drop (air, half-speed, stopwatch shows real physics time) → slow-mo
burst on "explode" → feather ~34 s fast-forward → 3D arrows explainer → air-molecule macro → vacuum (sky deepens,
ambience fades to silence, silent drop, both land on "same moment") → Moon (NASA astronaut + LM, 1.62 m/s²) → loop.
Physics all from assets/sim.js (melon 5 kg k .018; feather 1 g terminal .9 m/s).

**CC0 sources that work by script:** Poly Haven API (`api.polyhaven.com/files/<id>` → gltf 1k + includes;
HDRIs at dl.polyhaven.org; has street props, moon rocks, hammer; NO cars except covered_car, jacaranda_tree is
214 MB), ambientCG API (`/api/v2/full_json?q=` then `/get?file=<id>_2K-JPG.zip`; Bricks105 = real brick, 1.65 m/tile),
NASA 3D Resources on GitHub raw (Astronaut, Apollo LM — Draco-compressed), Commons (Blue Marble; PD/CC0 audio, but
API rate-limits ~5 downloads → 429). **403 to scripts:** kenney.nl, bigsoundbank.com (was fine before), OGA search.

**Gotchas:** async builds need `window.__hf.buildReady[key] = promise` (adapters/three.md) or early frames are black;
NASA GLBs need DRACOLoader (`assets/lib/three/jsm/libs/draco/`); `-x ** 2` is a JS SyntaxError that blanks the
canvas (validate --json shows it); Icosahedron/Polyhedron geometry is non-indexed → computeVertexNormals = faceted;
NASA astronaut is an A-pose single mesh facing +Z (chest box is the control unit, not the backpack) — pose arms by
rigid rotation about a measured shoulder pivot and rotate normals too; compute world points only after the parent
root's updateMatrixWorld (root at x=2000); portrait width trap again (fov 40 = ±11.6° wide); top-down shots need
camera.up set or lookAt rolls; sRGB hex for colours (linear 0.86 red = candy pink); photo-facade textures blur and
mis-scale up close — use tileable brick + real instanced windows.

**Sound:** library lacks splat/wind/ambience; real-sfx critique ended variety 6.6 (library size) and balance 7.0
(SFX ~9 dB under voice, intended); other axes 10.

**v2.1 (same day, picture-only, audio stream-copied):** user flagged the opening — building flashing, squeezed melon,
feather invisible. Causes + fixes: shadow camera re-centred every frame (texel swim = the flashing) → ONE fixed shadow box;
lintel/string-course back faces coplanar with the wall → pushed 1-2 cm proud; near 0.02/far 1500 → per-shot near 0.1/0.03,
far 900; melon stretched on x then rotated stood it up with a stripe pole at the lens → stretch the POLE axis (y), lay it
along x, face it side-on, soften stripes at the poles. New opening: frame 0 on the roof behind-right of the props (feather
nearest lens, contact-shadow blobs so nothing hovers), drone-rise Bézier crane to a full-building wide over a new plaza
(across-street blocks pushed back 25 m), ice ring marks the props, loop eases back to frame 0. Darker grimed brick
(onBeforeCompile world-y gradient), brick + real windows on the sides, AC units, downpipe, shop awnings, Poly Haven
island_tree_02 street trees (1.07 M tris, leaves alphaTest not blend), armor-style camera-riding motes, a distance-gated
hero spot. Frame-diff check (tblend difference + signalstats YAVG, spikes not at cuts) found one aim snap at a crane→hold
handoff (look ease ended later than the move) — make every ease end with its move.

**v2.2 + thumb 3 (same day):** user asked for a brown ledge (white feather reads), deeper DOF, and the top-down drop
"window light glitches". Cause: sill top level with the window reveal's floor box → z-fight seen from above; sill raised
4 mm. DOF: close-shot aperture ×2.2, maxblur .03. `?thumb` URL mode in scene.js (2× supersample, exposure 1.12, ap .009)
+ thumbnails/feather-melon-v2/grab.cjs grabs the canvas without captions → thumbnail-3-drop-test.png ("DROP TEST" + white
down arrow). Final = output/feather-melon-v2/feather-melon-v2.2.mp4 (audio stream-copied, −14.1 LUFS).

Related: [[armor-bullets-short]], [[armor-bullets-models]], [[ref-script-flow]], [[shorts-safe-zone]], [[ai-voice-disclosure]], [[rushborn-channel]]
