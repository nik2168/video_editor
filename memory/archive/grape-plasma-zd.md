---
name: grape-plasma-zd
description: 2026-11-05 first real Three.js video, 10 s Zack D-style grape plasma test; WebGL render proven on the 8 GB M1; awaiting user verdict
metadata:
  type: project
---

2026-11-05: 10 s 9:16 style study of Zack D. Films "Microwaving Two Grapes Creates Plasma". Project `src/hyperframes/videos/grape-plasma-zd` (`assets/scene.js` = all Three.js), output `output/grape-plasma-zd/grape-plasma-zd.mp4`. Own script/shots/models, nikhils-personal-voice, real SFX, no music. Not uploaded; awaiting user's verdict.

**WebGL facts:** `render --browser-gpu -w 2`, 300 frames at 1080x1920 with bokeh + bloom = 28 s; two renders frame-identical. MUST register a `window.__timelines["main"]` GSAP timeline with real duration even for pure Three.js: without it, 45 s readiness timeout and frames do not advance.

**Look gotchas:** ref is bright pale-blue high-key, not dark. Additive plasma washes out on a bright set: dim the oven at the burst. Fake grape translucency = lit back shell + opaque seeds + blended fresnel skin. Side-by-side seeds read as googly eyes: offset them. Energy as thin wavy rings, not blobs. Three 0.187: PCFSoftShadowMap removed, use PCFShadowMap; NeutralToneMapping keeps greens saturated.

**Sound:** src/assets/sfx-library has no hum/arc; used Wikimedia Commons "Microwave oven.ogg" (PD) and "1-eaf teliz.wav" (CC0 arc furnace), credits in assets/sfx/CREDITS.md. real-sfx variety flag on the crackle is intentional (one object).

Related: [[threejs-skills]], [[shorts-safe-zone]], [[natural-spoken-scripts]]
