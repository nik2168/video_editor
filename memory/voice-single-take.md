---
name: voice-single-take
description: "Voice generation = ONE take per sentence group (TRIES = 1); never re-record groups for pace; user called 10 retakes \"bullshit\""
metadata:
  node_type: memory
  type: feedback
  originSessionId: a8b7d7ff-b1d3-475b-939e-841d0d6ff550
  modified: 2026-11-21T18:53:56.477Z
---

User (2026-11-22, m1-air-2027): "why you recording 10 times… just record once". The Qwen voice.py pace loop re-voiced every group up to `TRIES = 10` when its pace fell outside the atempo window, making a ~1,100-word script take over an hour on the 8 GB Mac.

**Why:** the user wants the voice fast; small pace differences are fine; the retakes rarely changed anything.
**How to apply:** in every project's `build/voice.py` set `TRIES = 1` (one take, pace fixed only by the allowed atempo stretch, e.g. 0.92–1.14). Re-roll a single group only when the user flags it after listening (`--reroll chNN:i`). The auto re-roll for a take far too long or short (babble) can stay. Applies to [[otis-skill]] and all voice.py copies ([[voice-tts-tooling]]).
