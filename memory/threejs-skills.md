---
name: threejs-skills
description: 13 threejs-* skills installed 2026-11-05 from CloudAI-X/threejs-skills; web-oriented, so adapters/three.md governs timing and rendering in HyperFrames
metadata:
  type: reference
---

`~/.claude/skills/threejs-*` (13 skills, CloudAI-X/threejs-skills @ 0e18186, MIT, target three.js r186) installed 2026-11-05 for real 3D videos in HyperFrames.

They are written for live web pages (requestAnimationFrame, clocks, getDelta). Use them for look and technique only. `~/.claude/skills/hyperframes-animation/adapters/three.md` governs time and rendering: render from `hf-seek` time, `data-duration` on root, pixel ratio 1, assets loaded before seeking, no post-processing that depends on previous frames. Adapter examples pin three@0.181.2, so check APIs against that version or pin r186 consistently.

WebGL render proven 2026-11-05, see [[grape-plasma-zd]]. Existing 3D look ([[explainatory-motion-skill]]) is CSS 3D, not WebGL.
