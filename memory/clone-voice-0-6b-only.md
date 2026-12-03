---
name: clone-voice-0-6b-only
description: User rule 2026-11-27 - voice clones (Mark, Nikhil, any ref) use the cached Qwen3-TTS 0.6B Base model only; never download the 1.7B
metadata:
  type: feedback
---
Clone voices always run on `mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit` (already in ~/.cache/huggingface), never the 1.7B Base, and never start a model download.

**Why:** on 11-27 a Mark take on 1.7B silently spent 30+ min re-downloading the 1.7B weights (cache was incomplete); user: "don't download just use 0.6b model, and make it rule to use that one only for clone voice".

**How to apply:** kit `src/hyperframes/kits/3d-kit/voice.py` now uses 0.6B Base for every clone and sets HF_HUB_OFFLINE=1; older per-project voice.py scripts (bear-bed-rest, time-freeze) still name 1.7B, so switch them to 0.6B if reused. Still one take ([[voice-single-take]]). Mark = `VOICE=mark` (ref voice_preview_mark---casual-relaxed-and-light). Related: [[primary-voice]], [[voice-tts-tooling]].
