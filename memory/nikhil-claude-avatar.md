---
name: nikhil-claude-avatar
description: code-only rigged 3D avatar of the user at videos/nikhil-claude; v2 (2026-12-04) refined against the two-words boy; how to rebuild, user decisions, what is still weak
metadata:
  type: project
---
2026-12-02: built `videos/nikhil-claude/` from the user's brief "model everything yourself" (no base meshes, AI 3D, auto-riggers, nothing from `src/assets/avatar/nikhil/`; photo projection allowed).
Rebuild: `./build.sh` there (Blender 5.3 headless, ~90 s with proofs; `./bl <script>` runs one step). README has bones, shape keys, outfit switches, weak spots.

**2026-12-04 v2 refine** (user: "several errors", compare with the two-words boy). User decisions: offered the M02 boy's body with his own head (my recommendation) but chose **keep code-only, fix each error**; skin tone = **same as the boy** (measured 212,163,132 sRGB, `params.TONE`); outfit = **the boy's sweater + dark trousers**.
Done: photo gain-matched to TONE + lighting divided out (seamless patch edge), brows/lash line painted from landmarks, ear height-field, lips closed, hair rewrite (brown cap + 4,200 cards), bigger hands, Sweater/Trousers/Shoes as default outfit (old tee/hoodie/jeans kept as switches). v1 kept in `iterations/v1/`.
Useful tool: `./bl proof face` renders the model through each reference photo's fitted camera next to the photo + 50/50 overlay (`build.photo_cam`); `./bl proof boy` = side by side with boy.glb. The front photo is yawed -8 deg, so compare through its camera, never from straight ahead.
Finding: face geometry already matched the photo well; the faults were surface (texture, ears, hair, clothes), not shape.
Still weak (my view, user has not reviewed v2): hair, flat pale face, V-neck is a scoop, plain shoes. ArcFace score not run (no model on disk).
Older scan avatar: [[nikhil-3d-avatar]]. Boy model: [[two-words-reel]].
