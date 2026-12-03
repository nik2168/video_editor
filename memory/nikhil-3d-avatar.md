---
name: nikhil-3d-avatar
description: "2026-11-12 full-body 3D model of the user from front-only photos; pipeline, files, what's left (rig)"
metadata:
  node_type: memory
  type: project
  originSessionId: d2a38278-d986-41c9-9dca-7eed47aaffec
  modified: 2026-11-12T17:11:45.438Z
---

Reusable 3D avatar of the user in `src/assets/avatar/nikhil/` (sources in `src/`, intermediates in `work/`).
Pipeline (2026-11-12): FLUX Kontext HF Space → A-pose full body from suit photo (seed 7; face drifts) → paste real head back (rembg) →
Hunyuan3D-2.1 Space `/generation_all` (needs HF_TOKEN from repo `.env` HUGGINGFACE_TOKEN; anonymous quota too small) → 40k-face textured GLB →
`headcam.py` ortho head render → `facewarp.py` (mediapipe landmarks, piecewise-affine warp of close-up photo 87D6…PNG) → `bakeface.py` (Cycles bake, 4K) → `prep_rig.py` (1.75 m, feet at origin, roughness 0.7) →
`nikhil_static.glb` + `nikhil_mixamo.fbx`. `preview.py` renders front/3/4/side/back (+ `face` arg for close-ups).
Gotchas: gradio_client returns dicts for files (use `.get("value")`); OpenCV 5 dropped Haar (pin <5); Blender 5.3 via brew cask.
**v2 face refinement (2026-11-12, after user rated v1 face "25% match")**: v1 failed because the photo was warped onto a generic full-body head. v2 = separate head:
Kontext clean-shave of close-up (`work/shaved.png`, user wants NO beard) → Hunyuan `/shape_generation` octree 512 on head crop (shape-only fits the free quota; `/generation_all` needs 270 s = PRO) → `headprep.py` (decimate 120k, drop islands) → `headfront.py` + `align.py` (photo affine-aligns to mesh, 2.8% landmark residual) → `headmaps.py` (front map + blurred copy + procedural back hair/nape/ear skin) → `headbake.py` (front projection; back map for back-facing + side scalp above ear top; blurred photo on edge-on surfaces) → `graftfit.py` (landmark similarity bust→body, hands recolour) → `graft.py` (seat bust collar line on body collar top, delete old head + skin neck, keep bust throat V, scale 1.785 m — user's real height 178.5 cm) → `nikhil_static.glb` + `nikhil_mixamo.fbx`. v1 kept as `work/v1_static.glb`.
`likeness.py` = ArcFace (buffalo_s w600k_mbf) cosine vs real refs: v1 0.37/0.19 (webcam/video), v2 0.66/0.53, real-photo-vs-real baseline 0.70/0.54.
Lessons: never warp the photo to wrong geometry; don't paint "hair" on sideburn/cheek by rule (his sides are a short fade, skin in front of ear) — blur edge-on projection instead.
**11-12 late: hair/neck pass + native rig (no Mixamo).** User rated v2 ~80%; fixed black spots/collar (clean bisect cuts in `graft.py`, body skin recolour to one hue), brown front hair (hair neutralised in `headmaps.py`), back/side repainted as short fade per user's back-of-head screenshot. Work folder tidied: results in `work/`, intermediates + `body_src.glb` in `work/build/`.
Rig built live through the **Blender MCP** (`blender: uvx blender-mcp`, tools `mcp__blender__*`; needs session restart after adding + addon "Start MCP Server"): 21-bone armature "Rig" (Hips/Spine/Chest/Neck/Head, Shoulder/UpperArm/ForeArm/Hand .L/.R, UpLeg/Leg/Foot/Toe), bone-heat fails on the scan → weight a voxel-remesh "Proxy" (1.2 cm) then Data Transfer weights to the real mesh. Saved `nikhil.blend` + `nikhil_rigged.glb` (rest pose, no clips yet). No finger bones, no face shape keys yet.
Weak spots left: skin patch on back jacket collar, faceted throat seam, back/side hair is painted texture on a solid mesh (user said back/side hair still "has issue", not yet specified).
Next: user verdict on rig test pose → animation clips (idle/walk/wave/talk) + jawOpen/blink shape keys → Three.js test render.

**11-13 neck join redo (user: "head not connected smoothly", collar/back patch, pose "not looking good").** Root causes + fixes, all in `graft.py`/`rig.py`:
head was seated ~3 cm too low (collar "top" = back of collar, photo row 1385 = front tips) → `tz = zcollar + 0.022 - k*zb(1385)`; clean bisect cuts only; body's old skin neck stub is WELDED onto the new neck (BVH snap, height falloff) instead of deleted; hidden back-neck strip + stray back-collar skin faces re-pointed to a dark jacket UV. `graft.py` writes `work/build/rig_params.json` (collar top).
`rig.py` (run in live Blender via MCP `exec(open(rig.py))`, or headless) = whole rig build; neck weights explicit: head shell + welded skin blend Chest→Head over collar-2 cm..collar+1 cm, collar ring = Chest, so head turns without tearing. Lesson: surfaces that touch must share one weight rule; never let a blend zone cross the chin.
Still open: body deformation on big arm moves (AI body, boxy jacket shoulders), hair is painted on a solid mesh, faceted skin near collar sides.
