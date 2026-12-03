---
name: videos-folder-layout
description: 2026-11-21 input/ + output/ merged into videos/<slug>/ (fixed shape) + others/ for non-videos; code stays in src
metadata:
  node_type: memory
  type: project
  originSessionId: d762a1d9-fc17-4cac-8556-b7f42721b311
  modified: 2026-11-22T15:35:35.970Z
---

2026-11-21 (user request): input/ and output/ no longer exist. Every video is ONE folder `videos/<slug>/` with only:
`<slug>.mp4` (final), `thumbnail.<ext>` (chosen one, original extension), `upload.txt`, `script.txt`, and subfolders
`thumbnails/` (alternates), `iterations/` (previews, drafts, old scripts/upload versions), `assets/` (raw media), `config/` (facts.md, shot maps, cues, stems, srt, CREDITS, render .sh/.log).
Non-video stuff (brand kits, intros, cosmic-port/upload dumps, GTA raw, IG posts, repacks) → `others/<name>/`.
giant-light split into videos/giant-light (Short), giant-light-long, giant-light-growth; shared assets in giant-light/assets.

**RULE (user, 2026-11-22, after I saved a preview to output/ and they could not find it): EVERY file I make for a video goes in `videos/<slug>/` — previews and drafts in `iterations/`, the final as `<slug>.mp4`, thumbnails in `thumbnails/`, stems/cues/srt in `config/`. NEVER write to `output/` or `input/`, even when a skill, kit, build script or the Makefile says so: set the build script's output dir to `videos/<slug>/...` before the first render.**

**Why:** user wants one place per video, same layout everywhere.
**How to apply:** new videos go straight into videos/<slug>/ in this shape. Code stays in src/hyperframes/videos/<slug>. User said NOT to rewrite old paths: skills, kits, build scripts and the Makefile still say input/<slug> / output/<slug>, so read those as videos/<slug>/{assets,config,…} and point outputs there. Supersedes the folder notes in [[workspace-backup-layout]].

**11-21 (later):** archived stone-drop, layoffs-2026, giant-light, giant-light-long, giant-light-growth, claude-code-wrong to backup/<slug>/ (mp4 + upload.txt + thumbnail only; layoffs has no mp4). Their videos/ folders, src/hyperframes/videos kits and src thumbnails moved to ~/.Trash/video_editor-cleanup-2026-11-21. vorssaint-vs-paid + planet-pick deleted entirely (same Trash). Rebuilding any of these needs the Trash copy.
