---
name: 5-mcp-servers-short
description: "2026-10-07 Short \"Top 5 MCP servers for Claude Code\" — dark house style + motion borrowed from a white-theme ref reel; Qwen voice; build.mjs pipeline"
metadata:
  node_type: memory
  type: project
  originSessionId: 35eb67a5-529e-4029-b45a-f656474a7ce9
  modified: 2026-10-07T04:19:18.319Z
---

Slug `5-mcp-servers-short` (src/hyperframes/videos/, input/, output/). Order: Playwright, Higgsfield, Firecrawl, Context7, Chrome DevTools. Script is the user's final text (189 words, 75.9 s render); CTA "which of these MCPs are you already using? Tell me in the comments".

**Why:** user wanted a ref reel's transitions/representation (logo pill "First is…", floating card, ✦ bullets, starburst wipes, word-by-word captions) but kept OUR dark charcoal/orange style; no screen recordings — a centered terminal card instead; official logos everywhere; hook copies the top-5-skills thumbnail (2 revealed, 3 blurred with "?", backup/claude-top5-skills-short).

**How to apply:** pipeline = `make clone VOICE=nikhils-personal-voice MODEL=qwen TEXT_FILE=…` per paragraph (input/…/vo/p0-6.txt) → trim + join with 0.45 s gaps → `src/tools/voice-clean.sh --no-tighten --studio` → whisper-cli `-ml 1 -sow -oj` word times → `assets/timing.json` → `node build/build.mjs` writes compositions + index (SFX auto-placed). Reuse this for the next MCP/list Short. Logos: Playwright/Chrome from Simple Icons, others from each site's favicon or GitHub avatar (Context7 from upstash/context7 public/icon.png).
