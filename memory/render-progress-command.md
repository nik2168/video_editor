---
name: render-progress-command
description: ALWAYS paste the src/tools/render-progress.sh command in chat whenever a render starts (user rule 11-24)
metadata:
  type: feedback
---
Whenever any render starts (preview or final), give the user this in chat, ready to paste:
`/Users/nikhilkoshal/Documents/video_editor/src/tools/render-progress.sh`
**Why:** user 2026-11-24: "make a rule that whenever render start give that script to check progress always in chat"; don't write a new tracker.
**How to apply:** start renders with output to `src/hyperframes/videos/<slug>/renders/<name>.log`, with `@hf-progress {"done":n,"total":N,"code":"..."}` lines for custom renderers, and a process whose command line matches `hyperframes.*render` (the script's alive check). Example: charkhi-dadri build/render-final.sh + final.cjs. See [[videos-folder-layout]].
