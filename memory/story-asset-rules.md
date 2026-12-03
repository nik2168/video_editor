---
name: story-asset-rules
description: Hard asset rules for every video — banned memes, each asset ONCE (11-19; was 2), real (non-AI) stock only, sparse soft SFX
metadata:
  type: feedback
---

From the layoffs-2026 review (2026-11-08), for ALL future videos:
- NEVER use the surprised-Pikachu meme or the third-world-skeptical-kid ("boy staring") meme.
- Every meme, stock clip, cutout, evidence crop and photo appears ONCE per video (user 2026-11-19: "should not repeat same stock footage, meme, or visual more than once unless much necessary or relevant"). Brand logos may repeat. A truly necessary repeat goes in `check(..., allow={...})` and is capped at 2.
- Stock footage must be REAL. No AI-generated, CGI, 3D or cartoon clips. Pixabay tags many as "ai generated" (doktorkleinmusic's "tired man at screen" set, G3Remote office laptop, server aisles); the user also spots untagged ones, so look at a frame before using any clip.
- SFX: only a few soft pops and slide-in swishes at low volume. No bass hits, stamps, glitches, ticks or error sounds.

**Why:** the user saw repeated clips and memes, AI-looking stock and busy SFX as cheap. 
**How to apply:** `src/tools/stock.py find` filters AI/CGI tags; count asset uses in the shot generator before render; see [[story-mode]], [[story-mode-meme-density]].

**2026-11-08 follow-up (user: v2 "perfect"):** rules are now in the story-mode skill (SKILL.md decisions 6–8, edit.md §5/§8 + "Representations that worked"), in `~/.claude/youtube/voice.md`, and enforced by `src/hyperframes/kits/story/rules.py` `check(S, ROOT)` (self-test: run the file). Template pipeline = `videos/layoffs-2026/build/` (shots_v2.py, memes.py, sparse sfx.py). Mixkit is the first stock source.

**2026-11-19:** tightened to once after the anthropic-ipo audit found 14 doubles. rules.py MAX_USES=1 + allow=; it does not count ev-* crops or logos, so grep those yourself. When the stock pool runs out, Mixkit tag pages (mixkit.co/free-stock-video/<tag>/) list ids; download https://assets.mixkit.co/videos/<id>/<id>-1080.mp4, encode 8 s 1920x1080 30 fps silent, and add a CREDITS line (the checker requires it).
