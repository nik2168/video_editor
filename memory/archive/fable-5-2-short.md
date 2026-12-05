---
name: fable-5-2-short
description: 2026-11-10 Fable 5.2 launch Short (55.9 s), first light "editorial paper" look, own voice, align.py caption pipeline; rendered, not uploaded
metadata:
  type: project
---

2026-11-10: user asked for a Fable 5.2 / Mythos 5.2 launch Short "with my voice", then for an "entirely new white theme", subtle animation, script refined by me and approved before build. Project `src/hyperframes/videos/fable-5-2-short`, script + facts + captions in `input/fable-5-2-short/`, output `output/fable-5-2-short/` (main, no-music, srt, upload kit, one thumbnail). Rendered, awaiting listen, not uploaded.

**Light look (reusable):** paper #f5f2ea with faint dot grid + drifting orange glow, ink #17140f, one accent #d97757, white cards, Inter 800 + Instrument Serif italic for model names, real Claude starburst. All in build/kit.css + self-contained build/src/s1.html (no kit.js; scene()/rise()/pop() helpers, per-scene enter/exit direction, CVE dot grid collapsing into a black hole on one canvas). Stage y 560–1400, captions top y 212.

**Caption/cue pipeline that removes the four-cue-list reconcile of [[weight-space-60s-short]]:** `build/align.py` times a hand-written display script (`captions.txt`, digits like 32% / $8, one line per voice take) against whisper, clamped to each take's window (known from parts durations + GAP). Whisper starts a take's first word up to 0.7 s early in the gap, so clamp to the window. Output s1-words.json is in script spelling, so s1.html C("phrase"), sfx.py at() and srt.py all cue off the script, never off mishears.

**Gotchas:** Qwen slurred "safeguards on" / "forty out" (two whisper models agreed on the mishear = real slur): check each take alone with medium.en and --reroll. zsh doesn't word-split `$var` in for-loops, drive reroll loops from python. Bed: Digital Lemonade (CC BY) levelled to -16 LUFS, BED_DB -12.8; the weight-space bed is commercial, dark and only 47 s.

**Facts source:** launch post is anthropic.com/claude-fable-and-mythos-5-2 (not /news/...); system card PDF too large to fetch.

Related: [[shorts-safe-zone]], [[natural-spoken-scripts]], [[primary-voice]], [[claude-theme-thumbnails]]

**v2 voice (same day):** user said the voice "glitched while changing sentences and slow". Cause: one sentence per take (GROUP 1) joined over digital silence, so every full stop restarted the intonation. Fix: GROUP 170 (2-3 sentences per take, breaks at topic changes), GAP 0.25, 12 ms / 60 ms edge fades on each take, ATEMPO stays 1.0 because grouped takes already run ~12% faster (54.2 s -> 48.3 s, ~170 wpm). Final 50.0 s. align.py now merges caption lines per take and reads GAP/ATEMPO from voice.py. For this voice prefer grouped takes over one-per-sentence; old takes in assets/voice/parts-v1.
