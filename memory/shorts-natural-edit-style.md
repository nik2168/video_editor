---
name: shorts-natural-edit-style
description: "Code Nik edit rules after Shorts underperformed (2026-09-29): real UI fills the frame, real marks only, hand-drawn annotations, payoff at frame 0, loop ending"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 1bf689b6-113a-4516-a25f-efbf39d4a096
  modified: 2026-09-29T17:09:18.178Z
---

The user (2026-09-29) said the recent Shorts underperformed because they lacked natural icons and a natural feel, and weren't understandable from the thumbnail. They asked for real Claude Code logo and animation, never a look-alike, and a mix of video 1 (hyperframes-short) with video 6 (safari-extension-short).

In the old renders the real footage was tiny, about 1/4 of the frame height, and roughly 40% of each frame was empty.

**Why:** they want the viewer to understand the video in about 1 s from frame 0 or the thumbnail, through real UI rather than abstract motion graphics.

**How to apply** (built into `src/hyperframes/videos/claude-statusline-short/compositions/term.html`):
- The window shape follows the UI element being shown. Four clip-path modes:
  - FULL 1020x820
  - STRIP 520
  - CHAT 250: a single prompt line at z≈5.2. The camera reads along the prompt word by word with the voice.
  - BAR 300: chat box + status bar at z≈4.6
- Never put one UI line at the bottom of a big empty terminal.
- Animate the window shape with a `clip-path` inset, not top/height. `hyperframes check` flags top/height motion as integer-snapped.
- Use real marks only:
  - Clawd traced cell-for-cell from the creator's screenshot (`assets/logos/clawd.svg`).
  - The real spinner glyph cycle `· ✢ ✳ ✶ ✻ ✽`.
  - The Claude starburst recoloured #D97757.
  - App icons via NSWorkspace.
- Annotations are hand-drawn:
  - SVG rings and arrows drawn on with dashoffset, using `pathLength="1"`.
  - Highlighter swipes (screen blend) on real text.
  - Tilted label chips of 6 words or fewer.
- Frame 0 is the payoff: the real bar crops exploded big under the real chat box, then FLIP-ed into place. The last frame equals frame 0 for the loop.
- The palette comes from the real UI: charcoal #1f2229, Claude orange #D97757, the bar's green #7ee787. The user picked this over mint + yellow.
- The render's very first frame is captured before `tl.set(...,0)` applies, so also `gsap.set()` the frame-0 state at script load.
- Crop private paths out of user screenshots (e.g. the git screenshot showed a client project path). Don't invent a replacement path either.

Related: [[youtube-hyperframes-workflow]]
