---
name: film-look-kit
description: 12-04 Zack D-style realism stays in the Three.js kit (not Blender) — AO option, bk2glb.py for BlenderKit, film-look-test 0.12 s/frame
metadata:
  type: project
---
12-04: Blender EEVEE (ray tracing + volume fog + 1M grass) took ~150 s per half-size frame on the 8 GB M1; user asked why Three.js
is so much faster and wanted Zack D-quality tricks. Decision: keep realism in the 3D kit; Blender only converts models.

- `K/js/fx.js`: opt-in GTAO ambient occlusion via `lensAt(t)` → `{ ao, aoRadius }`; off by default (old videos unchanged).
- `K/bk2glb.py`: BlenderKit .blend → GLB (decimate, bake procedural colour, opacity image → alpha clip), then gltf-transform.
- Test: `src/hyperframes/videos/film-look-test` (Rocketbox girl, BlenderKit pine, low warm sun, haze, focus pull, AO) → 1080p30
  6 s in 21 s. Rocket-forest Blender scene dropped by the user.

**Why:** user wants Zack D-looking 3D fast on the M1, free tools only ([[free-tools-only]]).
**How to apply:** new 3D Shorts use the kit's look recipe + AO; BlenderKit models via bk2glb.py; see [[3d-kit]], [[3d-real-models-first]].

12-04: tried `/zach-d-films` (artemnovitckii/claude-animation-skills): user judged its cartoon shots "useless, not looking good"; REMOVED. Don't suggest it again.
