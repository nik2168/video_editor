---
name: tts-playground
description: "src/tools/tts-playground v2 — clone-only since 2026-10-11 (Qwen3 Clone + Chatterbox Multilingual); SSE live UI; gotchas (HF offline, 8 GB RAM)"
metadata:
  node_type: memory
  type: project
  originSessionId: 36c8f5ff-8882-4f39-a621-c2106ee6e12f
  modified: 2026-10-03T06:33:26.085Z
---

**2026-10-11: trimmed to 2 models at the user's request — `qwen-clone` and `chatterbox-ml` (both clone from ref audio).** Kokoro, Qwen CustomVoice and Chatterbox Turbo were removed from code and disk (weights deleted, kokoro-onnx dropped). Old takes from those models still show in history (MODEL_COLORS kept) but can't be restored. Notes below about the removed models are history.

src/tools/tts-playground (rebuilt 2026-10-03) tests Kokoro (ONNX, persistent worker), Qwen3-TTS 1.7B CustomVoice, Qwen3 Clone (Base, added 2026-10-03) and Chatterbox Turbo (MLX) on the user's M1 8 GB Mac. Run: `make playground` (= `uv run python src/tools/tts-playground/server.py`, project .venv) → :8000 (PORT/TTS_PORT overrides). Vanilla JS UI in static/, stdlib server + SSE.

**Why:** user wanted live accurate model-load %, CPU/RAM/GPU monitor, every model option, real-time audio, voice cloning, post-FX, history + A/B.

**How to apply:**
- mlx-audio pings the HF Hub on every load and can stall minutes on the slow link — server sets HF_HUB_OFFLINE=1; new models must be downloaded manually first.
- Only one MLX model fits in RAM (Qwen 4.5 GB, Chatterbox 3.5 GB incl. S3TokenizerV2 repo); loads switch automatically.
- Load % = real bytes via wrapped mx.load + batched mx.eval; timings calibrated in out/.load_stats.json.
- UI v3 (2026-10-03): user wanted ElevenLabs-style simplicity in a dark theme and chose vanilla JS over React: editor + Settings/History sidebar + bottom player, model picker and voice library modals, a details drawer (kept), presets (kept); A/B and run-all were removed from the UI. Only 1-3 "basic" controls per model are shown (`basic` flag in schema.py).
- Voice previews: every model × voice is pre-generated into out/previews/<model>-<voice>-v2.wav (loudness-matched to -18 LUFS) via `POST /api/previews/build`. A batch takes about 10-40 min on the M1; Qwen is slow under memory pressure.
- Chatterbox prepare_conditionals overwrites the built-in voice; engine restores it. Refs live in the shared src/voices/ library (brian.wav + .txt), see [[voice-tts-tooling]]. See [[claude-mods-short]].
- Processing (2026-10-03): postfx has 4 independent steps run on the raw take: Denoise (src/tools/deep-filter), AI enhance (src/tools/.venv-enhance Resemble, ~4 s per audio second plus ~8 s to start on M1 CPU), Clean-up (`enabled`) and Level (`level`, with modes Whole take / Even out (dynaudnorm) / Peak). `postfx.resolve()` maps old records (loudness used to ride on `enabled`). Repair results are cached as files[dn50 / dn50-en]. "process" jobs run on the single worker thread so they never overlap a running MLX model. The UI: ⋯ on History rows and on the player bar (static/js/takeMenu.js), and History multi-select with bulk Process / Delete.

**Hindi (2026-10-06):** 5th model `chatterbox-ml` = Chatterbox Multilingual, `mlx-community/chatterbox-fp16` (2.6 GB, MIT, 23 langs incl. Hindi, clones from ref).
- Controls: lang (default hi), exaggeration, cfg_weight, min_p.
- Its `prepare_conditionals(path, 24000, exaggeration)` *returns* conds, so mlx_engine caches them per (ref, mtime, exaggeration).
- It doesn't stream (one chunk per segment). The `_SENT` splitter now also breaks on `।`.
- Qwen3-TTS has no Hindi. `aufklarer/Chatterbox-Multilingual-MLX-fp16` fails to load in mlx-audio 0.5.7 (bundled S3 tokenizer keys).
- CosyVoice2 has no Hindi and isn't in mlx-audio 0.5.7.

**Voice language (2026-10-07):** `src/voices/<name>.json` `"lang": "hi"` marks a Hindi clip (set by the EN/HI chip in the voice library, or the toggle in Add voice).
- Whisper small.en turns Hindi into fake English. Qwen Clone in ICL mode with that wrong transcript *parrots the reference clip*, or fails with "no speech produced".
- So `schema.ref_text()` returns "" for Hindi voices, which means Qwen clones from the speaker embedding (x-vector) only.
- The Chatterbox Multilingual preview speaks Hindi only for Hindi voices; the built-in voice and English voices get English.
- Previews are made only for the model that is clicked or that the voice was added from, never for all models.

**2026-10-21: size select REMOVED at the user's request — Qwen Clone is 1.7B 8-bit only; 0.6B-8bit + 1.7B-bf16 weights deleted from the HF cache; presets now "Best" (no size). `repos_for` just returns the model repos.** History (2026-10-20): Qwen Clone had a basic "Model size" select (`size`: 1.7b-8bit default / 1.7b-bf16 / 0.6b-8bit, `schema.QWEN_SIZES` + `repos_for`). `mlx_engine.S.repo` triggers a reload when the size changes. Each take records `metrics.repo`, `swap_gb` and `swap_grew_gb`. The pill shows Swap, the player drawer has a Swap tile, and History rows show the size and "made in Xs".
**Sampling sweep (2026-10-20):** own voice, 3 hook lines, seed 172381339, two Whisper models.
- **0.6B at temp 0.9:** "Claude"→"plot" twice (medium.en).
- **0.6B at temp 0.7 / top_p 0.9 / rep 1.1:** clean. temp 0.6 gave an "every Every" stutter.
- **1.7B-8bit:** clean on all 4 presets. Kept our 0.9 / 1.0 / 50 / 1.5.
- **Presets:** "Best · 1.7B 8-bit" and "Best · 0.6B fast" are in `settings.js` BUILTIN_PRESETS.
- **Reference transcript** (src/voices/nikhils-personal-voice.txt) was verified accurate.
- **The 8 takes** are in History, labelled "tune <size> P0..P3".

**2026-10-20:** the "AI enhance" (Resemble) repair step was removed. Repair is now Denoise only. `postfx.resolve()` forces `enhance=False`, and `resolvePostfx` in util.js deletes it, so old History records still load and reprocess (verified).
**Pro voice in the playground (2026-10-20):** the Output and Process steps now have plain names:
- "Remove background noise" (DeepFilterNet)
- "Pro voice (sounds like a good mic)" with Strength Full/Gentle (`pro`, `pro_amount` "1"/"0.6")
- "Trim silence and add fades"
- "Set loudness"

The group labels are Voice / Trim & fades / Loudness. Pro runs `src/tools/voice/pro_voice.py --no-denoise --lufs -16` via postfx `_pro`, cached as `dn50-pro100` / `pro60`. Its cost estimate is `PROC_DEFAULTS["pro"]`. About 1.5 s per 22 s take.

**2026-10-23: size select RESTORED at the user's request.** `schema.QWEN_SIZES` (1.7b-8bit default / 0.6b-8bit), `repos_for` picks by `params.size`, `size` is a basic field, presets "Best" (1.7B) and "Best · 0.6B fast" (temp 0.7/top_p 0.9/rep 1.1). 0.6B-8bit (1.2 GB) re-downloaded and added to Makefile HF_MODELS. Preload at jobs.py:822 passes no params, so it loads 1.7B.

**2026-10-28: 3rd model `ming` (Ming-3.0-tts 0.5B, inclusionAI, MIT) added at the user's request.** It needs torch 2.6 + transformers 4.46.3, which clash with mlx-audio, so it runs as a worker process: `engines/ming_worker.py` runs in `src/tools/ming-tts/.venv` (gitignored; `make ming-setup` clones the repo, builds the venv and downloads the weights) and speaks JSON lines over stdin/stdout. `engines/ming_engine.py` drives the worker. `mlx_engine.load/unload/generate/active_bytes` hand `key == "ming"` to it.
- Unload kills the worker, so the one-model-in-RAM rule holds.
- Memory shown = MPS driver memory (RSS misses it, ~3 GB loaded).
- The voice picker puts the built-ins in `ref` as `ip:US_Emma|UK_George|UK_Charlotte`; `schema.clean` allows a ref field's `builtins`. "Designed voice" (ref "") uses the `style` description (VOICE_DESIGN). Cloning uses the voice's .txt.
- Output is 44.1 kHz, but the default export is 24 kHz.
- No streaming (one chunk per segment), and a segment can't be cancelled midway. About 5–7 s of compute per audio second on the M1.
- Verified 2026-10-28 via /api/generate (UK_George: load 15 s, 4.4 s audio in 31 s).
See [[ming-tts-trial]].
