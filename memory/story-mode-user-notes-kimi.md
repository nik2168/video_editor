---
name: story-mode-user-notes-kimi
description: "2026-10-24 user notes on the first Tech Report cut (Kimi) - no bg music, Fireship meme cutouts over evidence, fix only flagged voice parts, TTS fixes for AI/Opus 5.5/parkour"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3dd58dbd-17fa-4792-9501-a288f33d2f9c
  modified: 2026-10-23T21:13:34.257Z
---

User feedback on the Kimi K3.1 Pro v1 render (2026-10-24):

- **No background music in story videos.** The user said it "feels bad", and Fireship doesn't use it under the voiceover. Keep only SFX and the ident chime.
- **Memes in the Fireship way** (the user sent a screenshot of the Astra video at 0:50): a big frameless cutout bleeding off the frame edge, layered over the evidence it reacts to. No framed white meme cards centred on black. Meme clips run full-bleed. Use famous memes (Fry squint, Harold, Roll Safe, Dafoe "scientist", monkey puppet, Oprah). The user disliked the skeptical-kid and skeleton picks.
- **Only fix what's flagged.** When the user says the voice is bad in the first 1.5 min, regenerate only that part. Splice new audio onto the approved takes at a sentence boundary, and don't re-voice or speed-change sections the user liked.
  - **Why:** the user said "why are you generating all voices again just the first 1 and half minute has the issue".
- **The user likes game comparisons** in launch stories (Black Myth: Wukong, Assassin's Creed, Need for Speed), with more screen time on the actual game footage.
- **Lines:** "just say one thing that got attention", not "caught my attention" (avoid first-person "my attention").

**Qwen TTS fixes found (voice.py SAY):**
- Write "AI" without dots, since "A.I." inserted a gap before the next word.
- Write "Opus 5.5" as digits; the words "five point five" made "Opus … five point five" gap.
- Respell "parkour" as "par-koor".
- Avoid "Ezio" (it came out as "HCO").
- The s1 re-voice at atempo 1.1 felt better: about 200 wpm.

**How to apply:** default story-mode builds to no music and cutout memes. On voice complaints, re-roll only the flagged segments and keep approved audio.

Related: [[kimi-k3-1-pro-longform]], [[story-mode]], [[natural-spoken-scripts]].
