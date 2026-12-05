---
name: wood-frog-short
description: "2026-11-15 Tropical Nik Short \"frozen human vs Alaska wood frog\" remake of input/wodden_frog ref; Fable directs, Sonnet + Haiku peer sessions build; becomes compilation part between cheetah and cat"
metadata:
  node_type: memory
  type: project
  originSessionId: 97012d6b-63ac-44a8-81ff-10c6f4742b3f
  modified: 2026-11-15T05:12:18.393Z
---

User (11-15): remake `input/wodden_frog/ref_video.mp4` (61.6 s, lab capsule → cells/ice → frog in forest) with their own script and the Rocketbox girl (rb08) frozen in the capsule. Cost is the main constraint: Fable only plans, decides and does hard animation; peer sessions do the volume (video-editor-89 = Sonnet 5.5, video-editor-dd = Haiku 5.5 that day; peers reply by cross-session message, they could not address this session by name).

Plan: ~/.claude/plans/pasted-content-id-9c18-wooden-fog-happy-rose.md. Project `src/hyperframes/videos/wood-frog` (fork of cheetah-race), build contract in its CONTRACT.md (worlds lab/cells/forest as separate scenes, `st` params from shots.js, beat times only via assets/beats.js). Script v1 = input/wood-frog/script.txt (n1–n12, user text with grammar touch: "hundred years", "cells" not "bags"), Mark voice, ~58 s.

Compilation ([[weekly-compilation-plan]]): order becomes cheetah-race → wood-frog → cat-righting → car-lightning. 16:9 only: intro bridge = cheetah Earth zoom → Antarctica-like cold place → lab → capsule → girl's face (Short frame 0); outro bridge = frog hops off, one-shot glide left through the trees, day → dusk, into cat-righting frame 0 (running cat), the frog forest being "a few fields away" from the banner world. Replaces the cheetah→cat Earth seam the user found unnatural. See [[cheetah-race-short]], [[cat-righting-short]], [[delegation-by-model]].

**11-15 RENDERED (user: "perfect" on preview v1, then 1080p60 only, no 4K):** Short = output/wood-frog/wood-frog.mp4 (49.6 s, picture in wood-frog-picture.mp4, SFX v2 mix build/sfx/make3.py: user called SFX "crucial" — hero sounds near voice level, not ducked; v1 was far too quiet). 16:9 part = output/short_compilation/wood-frog-16x9.mp4 (65.6 s = 8 s bridge-in + Short + 8 s bridge-out; build/mk-land.py B=8 OUT=8, build/render.sh short|land). Bridge-out (assets/bridges.js, mine): trunk-wipe — truck left at dusk, an unlit black trunk fills the frame at SWO 5.3, world swapped to cat-righting behind it, eases onto cat frame 0 (PSNR ~40 dB vs output/cat-righting-16x9 frame 0). Sonnet's first outro (floating pole trunks + dip to black) was rejected. Frog = BlendSwap #29791 (CC-BY), hop clip src/assets/models/wood-frog/build/hop.py; heart = BlendSwap #12579 (CC-BY). Lessons: Sonnet needed 2–3 look-review rounds per world from stills (haze = doubled OutputPass, pole trunks never worked → HDRI backdrops instead); peers start renders unasked and restart killed ones, so say explicitly who owns the render; Whisper "a hundred" → "100" is a false mismatch. Open: forest floor looks flat/tiled in the outro glide; not combined with the other compilation parts yet; no thumbnail/kit; not uploaded.
