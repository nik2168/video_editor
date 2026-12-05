---
name: primary-voice
description: Primary clone voice is nikhils-personal-voice; bold/hifi/dailytalk removed 2026-11-09
metadata:
  type: project
---

**SUPERSEDED 2026-12-05 (default voice):** Mark is the default on all channels; see [[rules-all]]. The voice library list below is still accurate.


Voices left in src/assets/voices: nikhils-personal-voice (PRIMARY), nikhil_hindi_personal_voice, mark-el-6s, voice_preview_mark---casual-relaxed-and-light.

**Why:** user removed personal_bold_voice, ref-hifi-6097, ref-dailytalk-m on 2026-11-09. Older notes mentioning personal_bold_voice are historical.

**How to apply:** default Qwen clone / explainatory-motion voice.py = nikhils-personal-voice (settings GROUP 220, GAP 0.1, atempo 1.1 were tuned on the bold voice; re-check by ear). See [[voice-tts-tooling]].
