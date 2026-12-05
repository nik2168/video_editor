---
name: ming-tts-trial
description: 2026-10-28 Ming-3.0-tts-0.5b vs Qwen Clone 1.7B/0.6B shoot-out on the M1; runs on MPS only with an autocast patch; blind takes in output/voice-tests/ming-vs-qwen
metadata:
  type: project
---
2026-10-28: the user asked to try inclusionAI/Ming-3.0-tts (MIT; zh/en/de/es/fr/ko/ja, **no Hindi**) against Qwen Clone.
- Only the 0.5b fits (2.8 GB bf16). The tiny variant is a 7.9B MoE with 18 GB of weights, so it can't run on 8 GB.
- Setup is isolated in `src/tools/ming-tts/` (gitignored): `repo/` is the git clone, `.venv` is py3.10 with torch 2.6 and transformers 4.46.3. The bench scripts in `bench/` are `ming_gen.py`, `qwen_gen.py`, `score.py` and `lines.json`.
- MPS gotcha: Ming hard-codes `torch.autocast("cuda")`, so on a Mac f32 meets bf16 and MPSGraph asserts. ming_gen.py monkeypatches autocast to the real device. It also needs `PYTORCH_ENABLE_MPS_FALLBACK=1` (col2im falls back to CPU). macOS has no `timeout` command.
- Results with own voice, 4 lines: Ming RTF 6.2, 4.3 GB, WER ~3.5%, "model" heard as "modeller" once. Qwen 0.6B RTF 1.4, 6.5 GB, WER 1.4–2.8%. Qwen 1.7B RTF 3.9, 7.6 GB, WER 1.4–2.8%. Whisper read "Claude" correctly in every model.
- **How to apply:** wait for the user's blind verdict (index.html, key.json). If Ming loses, delete `src/tools/ming-tts/` plus the HF cache entry `models--inclusionAI--Ming-3.0-tts-0.5b`. See [[voice-tts-tooling]], [[tts-playground]].
