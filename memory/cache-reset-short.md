---
name: cache-reset-short
description: 2026-10-20 spoke Short 1 of prompt-caching anchor, "3 Things That Reset Your AI's Cache" (9:16, 43.4 s, v2) RENDERED, not uploaded; single-section 9:16 port of the anchor pipeline
metadata:
  type: project
---

Spoke Short 1 for [[prompt-caching-explained]] (anchor sOtCFvoTHY8, public 2026-10-20 7:30 PM IST).
- Project: `src/hyperframes/videos/cache-reset-short/`. Script: `input/cache-reset-short/script.txt`. Output: `output/cache-reset-short/cache-reset-short.mp4` + `.upload.txt`.
- It is the anchor's build copied and set to 9:16. `assemble.py` writes 1080×1920, injects `window.RL_SIZE = [1080, 1920]` before the kit, and has no music. The whole Short is one section (`s1-short`) cut on word cues.
- Voice: Qwen clone, 4 segments, all first try. `voice-clean --no-tighten --pro`. Whisper small and medium both clean.
- Stats: −14 LUFS, 10 cuts (15.5/min). The payoff stack is frame 0, and the last 0.4 s returns to it for the loop.
- Reusable template for the next Short: Short 2 "94,000 tokens for the price of 9,000".
- Not done yet: user listen, upload (`upload.py cache-reset-short --long prompt-caching-explained`), and setting the Related video.
- **v2 (2026-10-20), after user feedback:** "One. Two. Three." and the clipped hook sounded unnatural. Rewritten as full sentences ("The first mistake is…", "The second one is…", "And the third one is…"), and the big on-screen numbers are now 1st/2nd/3rd.
- **AI pronunciation:** voice.py's SAY mapping "AI" → "A I" made the clone say it choppily ("A, I"). It's now "A.I.", which works, but one seed still said "AI's" as "AS", so check every take with Whisper medium and re-roll that segment if needed.
