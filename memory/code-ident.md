---
name: code-ident
description: "CODE^ channel ident (2026-11-02) recreated from Cleo Abram's HUGE* ident: project, sound pipeline, gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: c17bb72d-5185-4e26-9ca0-86ad17e17970
  modified: 2026-11-02T10:59:47.550Z
---

2026-11-02: built a 6.4 s CODE^ channel ident (user swapped the * for ^; `^explained` footnote, SUBSCRIBE pill and cursor click), shot for shot after the ref `input/google-geothermal-long/ref/ident-huge.mp4`. Rendered to `output/code-ident/code-ident.mp4` (1080p30). Awaiting the user's listen. Meant as the intro sting for long-forms (first use: the geothermal long-form, [[google-geothermal-short]]).

- Project: `src/hyperframes/videos/code-ident/`. All 12 hard-cut scenes live in `compositions/ident.html`, at the ref's exact 24 fps cut times. Ref palette: lime #c6ff01, sage #b3bdb2, blue #0665fe, mauve #816a70, plum #693b56, teal #1b3f42.
- 3D type is real perspective extrusion: `build3d()` stacks per-letter copies at translateZ under the scene's perspective/perspective-origin. Font: Archivo variable (wdth axis); the `^` is set 1.3em with top .02em. Stretch scene (user feedback): letters grow UPWARD from a pinned bottom edge (C,O tall, D mid, E short), row starts 330 px low and rises as they drop back right-to-left; heavy scaleX made letters look like rotating coins, so keep scaleX ≥ 0.5.
- Sound: the ref music is licensed (Musicbed), so the beat is CC0 Freesound one-shots, added to `src/assets/sfx-library/drum/` with catalog and CREDITS entries. `build/beat.py` places hits at the ref's measured onsets. Gains were fitted by NNLS against the ref's 3-band envelope, then the 0.9 s and 3.0 s claps were boosted by hand. Envelope correlation ≈ 0.81; the ident lands at −16 LUFS, same as the ref.
- Gotchas: the 808 and kick samples swell for 30–90 ms, so beat.py aligns each one by its half-peak point. Fields of asterisks need a tiny depth (.035em) or their extrusion smears. `snapshot --against <ref.mp4>` gives side-by-side pairs.
