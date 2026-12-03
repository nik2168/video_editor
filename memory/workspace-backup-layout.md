---
name: workspace-backup-layout
description: 2026-10-25 cleanup — backup/ holds only rate-limiter-explained, caching-v2, php2shell, php2shell-short; input/output empty; media in src/assets; fresh src/hyperframes
metadata:
  type: project
---
2026-10-25 full cleanup:
- backup/ = rate-limiter-explained, caching-v2 (system design) + php2shell, php2shell-short. Each has {input,output,thumbnails,video}. Everything else deleted.
- input/ and output/ wiped empty.
- Reusable media moved to src/assets/{memes,music,sfx,footage,fonts,branding/rushborn,voices}.
- Voices kept: nikhils-personal-voice (used in videos) + nikhil_hindi_personal_voice only.
- src/hyperframes deleted and re-created with `hyperframes init` (v0.8.198, blank). Old kits/ (system-design kit.js, story edit.js/story.js, shorts portrait.css), templates/ and rushborn build scripts were DELETED on purpose — skills/docs that mention kits/ are stale and need rewriting.
- Only copies of the old kits now live in backup/*/video/ assemble outputs.

**2026-11-04 cleanup (user):** output/ now holds only jensen-myth-v2, google-geothermal-long-v2, last-real-programmers-puck, ai-bubble-pop. input/ is empty. Everything else moved to ~/.Trash/video_editor-cleanup-2026-11-04/{output,input} (4.4 GB), recoverable only until the Trash is emptied. So paths like input/<slug>/script.txt, facts.md, input/google-geothermal-long/style.md and input/non-ai-programmer named in other memories may be gone; rebuilding old videos fails because voice.py/srt.py read input/. Geothermal "cutaway" skill deferred until results (review ~2026-11-08) or a second video in that style; it would need style.md back from the Trash.

**2026-11-17 cleanup (user):** moved 5.6 GB to ~/.Trash/video_editor-cleanup-2026-11-17/{output,input,videos,thumbnails} (workspace 25G→20G). Story trio (layoffs-2026, nvidia-ceo-exit, google-geothermal-long-v3, all live): local mp4s, input/, videos/<slug>/assets gone; kept thumbnails, upload kits, srt, compositions. Abandoned drafts deleted outright: feather-melon-v2, spring-asteroid, gun-fire-sky, paper-gallery, grape-plasma-zd, paper-plane-space, sakura-model-compare (outputs, inputs, video projects, thumbnails). Pending Rushborn/Otis/anthropic-ipo untouched.

**2026-11-17 (2nd):** compilation-2 (cheetah-race, wood-frog, cat-righting +16x9, car-lightning, short_compilation, wodden_frog input) moved to backup/compilation-2/{input,output,video}. Gone from src/input/output; to rebuild, move folders back to input/<slug>, output/<slug>, src/hyperframes/videos/<slug>.

**2026-11-17 (3rd):** google-geothermal-long-v3 deleted entirely (working tree + Trash). Kits kept.

**2026-11-17 (4th):** deleted output/{tropical-nik-brand,paper-icons,otis-brand,nvidia-ceo-exit} + nvidia video project/thumbnails/Trash copies.
