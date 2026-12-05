---
name: cache-94k-short
description: 2026-10-20 spoke Short 2 "94,000 Tokens for the Price of 9,500" (9:16, 38.8 s) RENDERED, not uploaded; Sonnet 5.5 cache read = 0.1x (not 0.05x)
metadata:
  type: project
---

Spoke Short 2 for [[prompt-caching-explained]], built from the [[cache-reset-short]] template.
- Project: `src/hyperframes/videos/cache-94k-short/`. Script: `input/cache-94k-short/script.txt`. Output: `output/cache-94k-short/` (mp4 + upload kit).
- Numbers come from the B0 trace (`backup/how-claude-code-works/input/trace-summary.md`): 113,531 sent, 94,545 read from cache (83%), 8 new tokens, 4 request bars.
- **Pricing fact:** Sonnet 5.5 is $2/M input and $0.20/M cache read, so cache reads cost 0.1×. Only Opus 5.5 is 0.05× ($4 vs $0.20). The anchor memory's "0.05× on Opus/Sonnet 5.5" was wrong for Sonnet.
- **Honest framing:** say the cached tokens were "billed like ~9,500", not that the task cost 9,500, because cache writes (18,978 tokens at 2×) cost extra.
- Whisper small hears "billed" as "built" (medium is correct), so don't cue on that word.
- Not done yet: user listen and upload (`upload.py cache-94k-short --long prompt-caching-explained`).
