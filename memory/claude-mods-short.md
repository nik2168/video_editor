---
name: claude-mods-short
description: "2026-10-02 Short on Claude Code Mods built fully automated (ElevenLabs voice, no recording) with Sonnet 5.5; what shipped and the pipeline lessons (ElevenLabs timestamps, slow network, phone-width captures)"
metadata:
  node_type: memory
  type: project
  originSessionId: 72702f24-a68f-4047-90c4-d05f189eb1fa
  modified: 2026-10-03T04:26:39.371Z
---

`claude-mods-short` (HyperFrames, 1080x1920, 34.9 s, 2026-10-02), built in one session on Sonnet 5.5 after the user moved old videos to `backup/`. Topic: Anthropic's "Customize Claude Code with mods" post (claude.com/blog/claude-code-mods, Oct 1 2026). The user chose **fully automated**: no screen recording and no voice memo, and said they'd judge the voice and re-record their own if it's bad. See [[youtube-hyperframes-workflow]].

**State at hand-off:** video + upload kit + 4 thumbnails are in `output/claude-mods-short/`. The final voice is **ElevenLabs "Brian"** (premade voice nPczCjzI2devNBz1zQrb, eleven_multilingual_v2), generated from `ELEVENLABS_API_KEY` in the workspace `.env`; the earlier macOS "Reed" cut is in `output/claude-mods-short/archive/`. The key can do text-to-speech but lacks `voices_read` and `user_read`, so voices can't be listed (use known premade IDs, or the user enables the permission). If the user records their own: drop `input/claude-mods-short/audio.m4a`, run voice-clean, re-transcribe, update the GROUPS table in `compositions/captions.html` and the cue times in `build/zone.src.html`, then `node build/build.mjs`.

**ElevenLabs flow that worked:** POST `/v1/text-to-speech/<voice>/with-timestamps` gives audio plus per-character times. Then conform each phrase onto the scenes' existing onsets (ffmpeg atrim + adelay + amix, `-t` to cap length; never `apad`, it ran forever), run `voice-clean.sh --no-tighten --studio`, and map caption words from the alignment. Keep the key out of output (source `.env`, never print it).

**Kokoro variant (2026-10-03):** the user downloaded the model to `src/tools/kokoro/` (`kokoro-v1.0.onnx` + `voices-v1.0.bin`; the hyperframes tts cache copy was empty). A second cut `output/claude-mods-short/claude-mods-short-kokoro.mp4` lives in its own project `src/hyperframes/videos/claude-mods-short-kokoro/` (copy of the ElevenLabs project; the original was never touched). Voice `am_michael`, driven directly with `kokoro_onnx` from the project `.venv` via `build/kokoro-gen.py` (`gen` → one clip per phrase, one whisper pass on a gap-separated file, `place` → conformed wav + `assets/words-kokoro.json`). Whisper's word counts disagree with the script ("TypeScript" split, "your dot-env" merged), so words are matched with difflib and gaps interpolated. Scenes stay on the ElevenLabs phrase onsets; a `warp()` Proxy around the zone/top timelines plus retimed sfx maps each Eleven word time to the Kokoro one (`assets/warp-eleven-to-kokoro.json`). Don't anchor the warp after "Comment" or the loop-back frame drifts. Same thumbnails/upload kit apply to both cuts.

**Local Brian clone (2026-10-03):** the user approved the **Chatterbox Turbo** clone at **temperature 0.8** from the 14.45 s reference (Eleven take 14.96–29.41 s). It is now library voice `src/voices/brian` (wav + exact .txt + .json defaults; approved take in `src/voices/samples/`). Qwen3-TTS **Base** (downloaded 2026-10-03) also clones it (in-context, needs the .txt); Kokoro can't clone and the user declined a voice-search approximation. Chatterbox clips "dot-env" to "dot-in", so write it as "dot E N V" or "dot-envy". Tooling lives in [[voice-tts-tooling]]. Turbo was deleted 2026-10-11; use Qwen Clone (or Chatterbox Multilingual) for Brian now.

**Glitch lesson (fixed 2026-10-02):** v1 cut phrases at fixed offsets (first-char −0.03 s, last-char +0.10 s). ElevenLabs speaks "mods. A mod" and "example, this" back-to-back, so the cuts landed inside words (a leaked "A"/"th", double "this", hard clicks at ~1.8–2.2 s and ~18.0–18.3 s). `build/conform-eleven.py` now cuts only in silence (longest run below −60 dBFS, ~40 ms margins), uses the shallowest dip for continuous speech, fades every edge (6 ms in / 12 ms out), and asserts no overlap. Always measure cut-point energy before trusting TTS alignment; the cached take (`input/claude-mods-short/audio-brian.mp3` + `alignment-brian.json`) can be re-cut without spending more credits. The glitchy cut is archived as `output/claude-mods-short/archive/claude-mods-short-eleven-v1-glitch.mp4`.

**Why:** the user wanted to see what Sonnet 5.5 can do end to end without their own footage.

**How to apply / lessons:**
- Visuals are real: phone-width (520 px) headless captures of the article at DPR 4 (text fills the frame, still the real page), plus a real mod `env-guard` I wrote with the plugin-authoring skill and verified with `claude plugin validate` + `claude plugin test` (copy in `assets/mod/env-guard`). Phrase boxes from the capture drive the highlighter/ring positions (`assets/pages/pages.json`, injected by `build/build.mjs`).
- A Claude Code mod can't be screen-recorded headlessly, so the demo is a code card plus a plain "EDIT DENIED" strip, never a fake Claude Code TUI.
- TTS: `hyperframes tts` needs `HYPERFRAMES_PYTHON=.venv/bin/python` (project uv env; the old src/tools/.venv-tts is gone). The network was ~26–70 KB/s that day, so pip and model downloads took tens of minutes. Check `curl` speed before promising neural TTS.
- `@hyperframes/core` isn't installed in project folders, so `carve.mjs` can't run; I put the static music EQ dips (160/400/1600/2500 Hz) in `data-fx-chain` by hand.
- A `rm` using a shell variable is blocked by the safety check; use literal absolute paths. Piping a long Node script into `| head` kills it before it writes its output file.
- Hook-title chips can cover real text: keep chips ~78 px above a card's top edge.
