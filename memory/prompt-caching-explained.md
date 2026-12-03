---
name: prompt-caching-explained
description: 2026-10-19 week-1 anchor "Prompt Caching Explained in 4 Minutes" (16:9, 3:41) RENDERED — output mp4 −14 LUFS, 42 cuts (11.4/min), upload kit done; next = user listen, thumbnail, upload Sat 10-24
metadata:
  type: project
---

This is the week-1 anchor from `docs/channel-plan.md`. The project is `src/hyperframes/videos/prompt-caching-explained/`, the script is `input/prompt-caching-explained/script.txt`, and output goes to `output/prompt-caching-explained/`. Plan target: upload **Sat 2026-10-24**. Spoke Shorts: "3 things that reset your AI's cache" (Sun) and "94,000 tokens for the price of 9,000" (Tue). The live idle-cache Short gets this video as its Related video.

**Built 2026-10-19:**
- 8 sections, total 220.8 s, all in look B ([[edit-style-v2]]).
- Shared helpers are `build/edit.css` and `build/edit.js` (window.ED: cuts with whip-in, push, slam, pop, u, hl, draw, stamp, count), inlined by assemble as `/*@EDIT_CSS*/` and `/*@EDIT_JS*/`.
- Real assets:
  - tmux capture of Claude Code (`assets/term/hi.json`)
  - Claude pricing and cache-multiplier tables
  - OpenAI and Gemini docs lines
  - logos
  - the real usage block and token counts from the B0 trace
  - the published caching-v2 thumbnail
- Voice: `src/voices/nikhils-personal-voice` via Qwen. Each take is polished with `voice-clean --no-tighten --studio` (rendered that way; future rerolls use `--pro`, since `--studio` was removed 2026-10-20) and checked with Whisper small + medium (`build/check/`).

**Script changes made for TTS (each verified on both models):**
- "message to Claude" word order
- "isn't only about Claude"
- "doesn't last forever" (the clone says "live" as "leave")
- "sends the whole conversation again" ("resends" is heard as "resents")
- s4 read price: "and on the newest models, even less" (0.05× on Opus 5.5 only; Sonnet 5.5 is 0.1×, corrected 2026-10-20)

**Gotchas:**
- `RL.cues` matches case-insensitively from the start, so `at("If")` / `at("The")` hit earlier "if" / "the". Always cut on 2-word phrases.
- GSAP selector strings are document-wide and sections reuse #sh/#cam ids, so ED scopes them with `q()`. Never call `tl.to("#sh1")` directly.
- Labels inside a zooming `.cam` slide into the watermark. Keep labels outside the cam.
- Whisper writes "cache" as "cash", so cues need alt spellings.

Related: [[channel-strategy]], [[no-parallel-ml-jobs]].

**Rendered 2026-10-19:**
- `output/prompt-caching-explained/prompt-caching-explained.mp4`: 1920×1080 at 30 fps, 220.8 s, −14.0 LUFS, −1.2 dBFS peak, 42 scene changes (threshold 0.1), which is 11.4 a minute.
- The upload kit is `prompt-caching-explained.upload.txt`. Title pick: "Prompt Caching Explained in 4 Minutes" (100/100).
- Thumbnails: the user picked v2 (one-object "❯ hi" card + "$1.60.") and deleted v1/v3/v4 (2026-10-19). They asked for solution-angle variants ("user should be able to see the video helps them find a solution"): v5 the-fix ($1.60 → 4¢), v6 FIX IT stamp, v7 keep-it-warm toggle. The Test & Compare suggestion is v2 vs v5 vs v7. Sources are `src/hyperframes/thumbnails/prompt-caching-explained/thumb-*.html` + `shot.cjs`. (Original note: `output/prompt-caching-explained/thumbnail.png`, source `src/hyperframes/thumbnails/prompt-caching-explained/thumb.html` + `shot.cjs`). Upload: user picked title 3 "Why Your AI Bill Jumps 40x After a 1-Hour Break" + thumbnail-v2-one-object, scheduled Tue 2026-10-20 7:30 PM IST (14:00 UTC), synthetic flag off. Route: user drags mp4 into Studio, then `upload.py fill prompt-caching-explained --title 3 --thumb v2-one-object --publish-at 2026-10-20T19:30:00+05:30`. Not done yet: the user listen-through, the upload, and the 2 spoke Shorts.

**Pro-voice version (2026-10-20):** `output/prompt-caching-explained/prompt-caching-explained-pro.mp4` (221.1 s, −14.0 LUFS).
- One EQ was measured on all 8 sections joined together; voice at −16 LUFS so the music balance is unchanged.
- The studio takes are backed up in `assets/voice/studio-backup/`, so the project's `assets/voice/*.wav` are now the pro takes.
- Time: voice 22 s, render 4 m 31 s (`-w 2`), master 16 s.
- s6 `#s6-rb` got `data-layout-allow-overlap`, because the shifted timing made `check` flag the counter tag (false positive).
- User picked pro (2026-10-20): deleted the studio upload from YouTube and the local studio mp4. The pro render is now `prompt-caching-explained.mp4` (221.1 s). The fill dry-run is OK.
