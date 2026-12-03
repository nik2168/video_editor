---
name: haiku-5-5-short
description: "2026-10-08 Short 'Claude Haiku 5.5' (46 s) — news Short with real anthropic.com crops + animated windows, Brian voice via Qwen; reusable page-crop pipeline"
metadata:
  node_type: memory
  type: project
  originSessionId: 924a0182-144f-43c3-8988-a86c110ea01a
  modified: 2026-10-08T17:38:32.327Z
---

Slug `haiku-5-5-short` (src/hyperframes/videos/, input/, output/, src/hyperframes/thumbnails/). The user asked for "the next Shorts" and redirected from the planned Skills spokes to a timely **Haiku 5.5** Short (launched 2026-10-07), 40–50 s, with:
- crops of real Anthropic pages
- our motion graphics plus an animated terminal
- real logos only
- the ElevenLabs voice via Qwen3 (`src/voices/elevenlabs`, `--model qwen`)

The CTA was left to me.

**Build:** a copy of [[top5-trending-skills-short]]. Only `build/scenes.src.html` was rewritten:
- frame 0 and the loop frame are a price card ($1.00 struck → $0.10, −90%)
- launch page scroll with highlighter swipes
- Terminal-Bench bar race plus the real table row
- effort slider
- `.claude/agents/*.md` file with `model: haiku`, then planner → 3 Haiku workers
- footnote "catch" (−90% → ≈−75%)

`build.mjs` injects `assets/pages/pages.json` as `/*__P__*/`. Highlight boxes are in CSS px relative to each crop.

**Page captures:** `assets/pages/*.png` at DPR 3 via an element-screenshot script with `Range.getClientRects` for highlight boxes.
- Remove only `position:fixed` elements. Removing sticky ones deletes the benchmark table.
- `tr` rects read 0 on that table, so its row boxes were measured from a 1× crop.
- The real Haiku icon is `platform.claude.com/images/dashboard-discovery/bird.svg`, a cream/black bird. Show it on a #faf9f5 tile.

**Whisper:** writes numbers as digits ("90%", "0", "39", "75%"), so cues take arrays like `["ninety","90"]`.

**RAM lesson:** the first Qwen take thrashed for 12 min with swap at 13.5/14 GB. The cause was 13 orphaned `voicelense/backend` multiprocessing workers (ppid 1, days old) plus 2 Gradle daemons. The user OK'd killing them, and after that each take took ~2.5 min. Before a clone run, check `ps` for those orphans (see [[voice-tts-tooling]]).
