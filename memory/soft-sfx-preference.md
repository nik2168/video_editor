---
name: soft-sfx-preference
description: User finds bright repeated SFX (ticks, sparkles, glass ticks, pings, chimes, door creaks) harsh; wants subtle scene-relevant sound, keeps whooshes + footsteps
metadata:
  type: feedback
---

User (11-17, bear-bed-rest v1): "sound effects specially are so harshhh, choose the ideal sound effect subtle and relative to the scene; some of the sfx are good like swoosh, or bear walking."

**Why:** repeated bright sources (src/assets/sfx tick.wav 73 % >4 kHz, sparkle.mp3 84 %, glass-tick / ping / chime = 2–5 kHz tones) and door-creak stand-ins read as harsh and generic. The user likes whooshes and real footsteps.

**How to apply:** before a mix, measure each source's spectrum (energy >4 kHz, 2–5 kHz). Low-pass or drop the bright ones, cap repeats (a clock no faster than 0.14 s), and choose foley that matches the action (cloth rustle, soft thump, drips, paws) instead of UI ticks. Related to [[bear-bed-rest-short]] and [[shorts-hooks-no-music]].
