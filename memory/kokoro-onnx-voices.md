---
name: kokoro-onnx-voices
description: 2026-11-02 Kokoro preset voices via kokoro-onnx (not mlx_audio/misaki); 4 male takes in output/voice-tests/natural-en/kokoro
metadata:
  node_type: memory
  type: project
  originSessionId: 20d9f320-8bb0-4706-b376-eee4a9a18ca0
  modified: 2026-11-02T18:27:48.448Z
---

User wanted natural, fluent male English voices (MKBHD / Mrwhosetheboss feel) and chose to use Kokoro preset voices directly, not as Qwen clone refs.

- Setup: `kokoro-onnx` in .venv + `~/.cache/kokoro-onnx/{kokoro-v1.0.onnx, voices-v1.0.bin}` (GitHub release model-files-v1.0). Python: `Kokoro(onnx, bin).create(text, voice=, speed=, lang="en-us"|"en-gb")`.
- Don't use `misaki[en]` (mlx_audio kokoro path): its install hung for over 30 min on 2026-11-02.
- Male voices: am_adam/echo/eric/fenrir/liam/michael/onyx/puck, bm_daniel/fable/george/lewis. Test takes for am_michael, am_fenrir, bm_george and bm_fable are all Whisper-clean.
- Qwen Base ignores `instruct` with a clone ref (mlx_audio ICL path). Instructions only work on the CustomVoice/VoiceDesign checkpoints.
- Also added open-licence refs `ref-dailytalk-m` (CC BY-SA) and `ref-hifi-6097` (CC BY) to src/assets/voices/. Never clone real creators' voices.
- clone.py sentence splitter breaks on "G.P.U." (the HiFi-6097 ref crashed on it); write "GPU".

**Why:** the personal_bold_voice ref is a stiff calibration read, and the user found the clone lacking on English words.
**How to apply:** for preset-voice narration use kokoro-onnx. See [[voice-tts-tooling]] and [[tts-playground]].
