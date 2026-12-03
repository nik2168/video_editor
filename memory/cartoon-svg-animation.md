---
name: cartoon-svg-animation
description: 2D cartoon character animation in HyperFrames via inline-SVG rig + CC0 SFX sourcing; first done for rainy-bus-stop (2026-10-01)
metadata:
  node_type: memory
  type: project
  originSessionId: 7a4c7335-1ee8-4d31-a9e6-41f971687ac4
  modified: 2026-10-01T19:09:23.950Z
---

The user asked for a short 4:3 2D cartoon: a girl at a bus stop, rain, a giggle, a lightning scare, about 7 s with real SFX. They gave `~/Downloads/images.jpeg` as the look reference: a soft anime illustration. Built as `src/hyperframes/videos/rainy-bus-stop`, output in `output/rainy-bus-stop/`. They approved the stills on the first pass ("seems good build the video").

- **Approach that worked:** one sub-composition with an inline SVG world.
  - **Rig:** the girl is a hand-drawn SVG rig of nested `translate` wrappers plus `rotate` groups. A plain object `R` is tweened on a separate paused GSAP timeline, and a driver tween on the main timeline seeks it on twos (12 fps), then writes the transform attributes. This avoids GSAP's svgOrigin quirks.
  - **Faces:** expressions are opacity-swapped face groups.
  - **Rain:** SVG `<pattern>` tiles. Tween the pattern's `attr.y`, and give the pattern explicit `x="0" y="0"`, or `check` throws a console error.
- **Registry:** `camera-shake` has no decay envelope, so for an impact shake hand-write seeded decaying keyframes.
- **SFX with no HeyGen credential:** a subagent found good CC0 audio on BigSoundBank (rain, drips, splash, birds), Wikimedia Commons (giggles) and OpenGameArt (scream, thunder). Real giggle/scream clips exist but come from different voices. Credits go in `assets/sfx/CREDITS.md`.
- Process the user accepted: plan → stills sheet (key frames + face crops) → build → master to −14 LUFS.

- **3D version (2026-10-02, `src/hyperframes/videos/rainy-bus-stop-3d`):** the same story rebuilt in Three.js in a single-file index.html, using the same sounds.
  - **Character:** the CC0 VRoid avatar "Sendagaya Shino", from OpenGameArt's "vroid-studio-cc0-models" pack, loaded with `@pixiv/three-vrm`.
  - **Vendoring:** three r181 and three-vrm live in `assets/vendor`, with bare `three` imports rewritten to relative paths.
  - **Posing:** done procedurally with `aimChain` direction vectors in the VRM0 normalized frame (forward −z, her left −x).
  - **Physics:** spring bones are re-simulated from t=0 on every seek, which keeps them deterministic. It still rendered in about 26 s.
  - **Lesson:** a lightning bolt from the sky sits mostly above the frame, so tilt the camera up just before the strike.

**Why:** a non-tech side project; future cartoon requests can reuse the rig and sourcing pattern instead of re-deriving them.

**How to apply:** for another cartoon, start from `compositions/bus-stop.html` (rig, faces, weather FX) and show a stills sheet before animating.
