---
name: claude-api-credits-short
description: "2026-10-08 Short on Max/Team monthly API credits (50 s) — copy of [[haiku-5-5-short]]; reusable build/capture.cjs spec-list page capturer"
metadata:
  node_type: memory
  type: project
  originSessionId: 924a0182-144f-43c3-8988-a86c110ea01a
  modified: 2026-10-08T18:22:55.359Z
---

Slug `claude-api-credits-short` (src/hyperframes/videos/, input/, output/, src/hyperframes/thumbnails/). It's the follow-up to [[haiku-5-5-short]], and the user picked this topic from 4 options.

**Content:**
- Max 5x $100, Max 20x $200, Team $20 Standard / $100 Premium per seat, pooled and capped at $500
- Claim: claude.ai → Settings > Billing → API credits → "Link organization"
- Covers the API, Agent SDK, `claude -p`, Managed Agents and Playground
- Not interactive Claude Code, the apps or extra usage; no rollover
- Hook: $200 + "expires every cycle". Haiku math: $200 ÷ $0.10 = 2B input tokens

**Source of truth:** support.claude.com/en/articles/17154008 (linked from the sidebar of article 8977456, not found by web search). The `claude -p` coverage comes from article 15036540.

**Reusable:** `build/capture.cjs` takes a SPECS list (`[name, url, selector, text, {key: phrase}]`) and writes DPR-3 crops plus `pages.json`.
- `shot()` and `marks()` accept a crop rect, so a wide 812 px table can be zoomed to just its first columns.
- Whisper writes "claude dash p" as "Claude-P" (norm `claudep`).
- Running Chrome captures during a Qwen take slowed that take ~5×. Capture before or after voice generation, not during it.
