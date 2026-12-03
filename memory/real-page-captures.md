---
name: real-page-captures
description: "How to capture real web pages (benchmark charts, pricing tables) as high-DPR stills for Code Nik Shorts; the local puppeteer + Chrome paths and the sources that worked"
metadata:
  node_type: memory
  type: reference
  originSessionId: c75913dc-f8b0-4882-b30c-56e94ee7e9f4
  modified: 2026-09-30T08:25:15.403Z
---

Real pages count as "real UI" for news/benchmark Shorts ([[shorts-natural-edit-style]]). Capture them headless at a high DPR so the camera can punch in without blur.

- **Browser:** `puppeteer-core` from the npx cache (`~/.npm/_npx/057719ec5b9b5cc4/node_modules/puppeteer-core`, loaded with `require`) driving HyperFrames' `~/.cache/hyperframes/chrome/chrome-headless-shell/mac_arm-*/chrome-headless-shell-mac-arm64/chrome-headless-shell`. There is also a Playwright Chromium in `~/Library/Caches/ms-playwright`.
- **Method:** viewport 1440 wide, `networkidle2` plus an 8 s wait, hide fixed cookie banners, then `page.screenshot({clip})`. Use DPR 4–6 for the region you'll zoom into. The 2026-09-30 script is `clip.cjs` in that session's scratchpad; rewrite it if needed.
- **Sources that rendered fine headless on 2026-09-30:**
  - `artificialanalysis.ai/`: the home-page Intelligence Index bar chart, at CSS region ~(250,1640,1180,660).
  - `platform.claude.com/docs/en/about-claude/pricing`: the "Model pricing" table, including Anthropic's own per-model icons (Fable blue, Opus orange, Sonnet light). Crop those icons as real marks to tell the Claude models apart.
  - `openai.com/api/pricing/`: the model price cards.
- **Blocked:** x.com posts return 402.
- **Screenshot cleanup:** macOS screenshot names contain a narrow no-break space before "PM", so reference them with a glob. Patch text-selection highlights and I-beam cursors out of user screenshots by overlaying pixels from an identical cell in the same column with ffmpeg crop + overlay.
