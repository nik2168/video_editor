---
name: voice-tts-tooling
description: Python/TTS tooling layout since 2026-10-03 — one uv env, Makefile entry points, src/voices/ library, clone CLI, playground with Qwen Clone; 8 GB RAM limits
metadata:
  type: project
---

**NOTE 2026-12-05:** clone model = 0.6B only ([[clone-voice-0-6b-only]]); default voice Mark ([[rules-all]]).


Since 2026-10-03 every Python tool runs in **one uv env** (`pyproject.toml` + `uv.lock` → `.venv/`, Python 3.11, pinned `mlx-audio[tts]==0.5.7`, `mlx==0.32.3`)  (kokoro-onnx dropped 2026-10-11). It replaced the hand-made `src/tools/.venv-qwen` and `src/tools/.venv-tts`; `src/tools/.venv-enhance` (Resemble Enhance, torch) is still separate. The user asked for uv + a Makefile so things run with one command.

- `make help | setup | playground | stop-playground | clone | voices | models | enhance-setup`. Make takes `VAR=value`, not `--flags`: `make clone VOICE=<voices name | any audio/video file> MODEL=chatterbox|qwen TEXT=… | TEXT_FILE=… [TEMP SEED NAME PLAY=1]`.
- `src/voices/` is the shared voice library: `<name>.wav` (≤15 s, cut at the latest near-quietest point after 8 s, which works with music beds) + `.txt` (whisper via `npx hyperframes transcribe`) + `.json` per-model defaults. The playground's REFS points here; playground uploads get auto-transcribed.
- `src/tools/voice/clone.py`: `MODEL=chatterbox` = Chatterbox **Multilingual** since 2026-10-11 (Turbo deleted; conds = `prepare_conditionals(ref, 24000, 0.5)`, lang hi/en from voice .json); Qwen Base via `generate(ref_audio, ref_text)` (ICL). Takes go to `output/voice-tests/` (gitignored).
- The playground (`src/tools/tts-playground`, v2 built by the peer session "tts-playground-v2-upgrade") has a 4th model, `qwen-clone`, with per-model RefPickers (`state.refPickers[id]`).
- **The machine has 8 GB RAM.** One big MLX model at a time. With the playground holding a model, a clone run was about 7× slower (swap). Stop the playground before `make clone`.

See [[claude-mods-short]] for the Brian voice.

**RAM check lesson (2026-10-15):** `ps` RSS hides compressed memory. Before a clone batch run `top -l 1 -o mem -n 12 -stats pid,command,mem,cmprs`; a Gradle daemon (2.6 GB compressed) plus 3 orphaned `voicelense/backend` workers (~600 MB each, ppid 1) made one Qwen segment take 490 s instead of 55 s. Ask the user, then kill them (Gradle restarts itself); speed returned to ~30-50 s per segment. Do this check up front, not by RSS.

**Own-voice clone and the word "Claude" (2026-10-19):** with `src/voices/nikhils-personal-voice`, "Your next Claude message" came out as "cloud / flawed / plot" in 8 takes. The spellings Clawd, Claude, Klawd and Clawed all failed, as judged by Whisper small.en + medium.en. Rewording to "Your next message to **Claude**" (the name not right before a noun) was clean in 3 of 3 takes with the Clawd SAY spelling. Check every "Claude" with both models.

**Lighter Qwen model test (2026-10-20):** with the playground stopped, 3 lines, own voice. Peak memory / seconds of compute per second of audio:
- 1.7B-bf16 (current): 8.46 GB / 5.4 (swaps on 8 GB)
- 1.7B-Base-8bit: 7.48 GB / 1.9
- 0.6B-Base-8bit: 6.54 GB / 1.2

Whisper was clean on all of them, except one "Claude"→"cloud" on medium.en for the 0.6B.

Blind takes are in `output/voice-tests/model-ab/` (the letter→model key is in `.stats.jsonl`). Both 8-bit models are downloaded.
qwen3-tts-flash / VC-Flash = Alibaba cloud API only (no weights). OmniVoice = CC-BY-NC weights, so skip it.
User's blind verdict: B (bf16) and C (8-bit) sound about the same, and A (0.6B) is clearly less natural. **Default is now 1.7B-Base-8bit** in Makefile, clone.py, playground and prompt-caching voice.py. The user wants all 3 weights kept for now (don't delete them), selectable in the playground.

**Removed 2026-10-20 (user decision after blind listening):**
- Resemble Enhance (`--enhance`, `src/tools/.venv-enhance` 1.6 GB, playground "AI enhance"): sounded "too compressed", ~5 s of compute per second of audio.
- LavaSR (`--bwe`, `src/tools/voice/bwe.py`, `.venv-bwe`): rebuilt the highs above 9 kHz, but it was inaudible. It also had a −75 dB hiss at 17–24 kHz.
- ffmpeg exciter (`--excite`): inaudible.

Don't bring them back. The win is `--pro` (below). Remaining audio stack: deep-filter, voice-clean.sh (`--pro`), pro_voice.py + pedalboard, master-loudness.sh, Whisper.

**Studio chain tone (2026-10-20):** the user found the `voice-clean.sh --studio` chain "too sharp" on their Mac-mic voice. Measured, it's about 10 dB brighter than raw, from the −8 dB cut at 160 Hz plus +2 dB at 3 kHz and +5 dB above 10 kHz. "warm"/"warmer" variants (in the bwe-ab folder) were liked better; the default isn't changed yet.

**Auto "sound engineer":** `src/tools/voice/pro_voice.py` (pedalboard 0.9.26 in `.venv`; matchering skipped because there's no reference clip).
- Measures the speech spectrum and compares it to the ANSI S3.5 speech spectrum plus a broadcast tilt (−2 dB mud, +2 dB presence), matched by median level.
- The EQ is smoothed over about 1.7 octaves and capped at ±4 dB, with no boosts above where the real content stops. Two correction passes.
- Then: compressor at 3:1, de-esser, −14 LUFS, −1 dBTP (with a top-up step, because linear loudnorm undershoots on peaky takes).
- Lesson: on a 10 s clip, narrow smoothing chases vowel dips. Matching levels on 500 Hz–1 kHz put almost every band at −4 dB.
- User verdict: both full and gentle sound "like a high-end mic", almost the same. Wired in as `voice-clean.sh --pro` (PRO_AMOUNT env, default 1.0), which writes `<name>-pro.wav` at −14 LUFS. Not yet tried on Qwen TTS takes.

**`--studio` removed (2026-10-20):** on the Qwen hook, the user judged `--pro` "much cleaner and better" (studio's tone was −13.9 dB vs pro's −21.9 dB, i.e. sharper). Voice polish is now `voice-clean.sh --no-tighten --pro`, for TTS takes and mic recordings alike. On the clone, the EQ cuts 200–500 Hz mud by about 2–3 dB.
