---
name: rate-limiter-longform
description: "2026-10-04 \"Rate Limiter explained\" — 16:9 5:40 long-form recreating ref_video.mp4's motion style (Hindi @engineeringdigest.in reel) in English with the Brian voice via Qwen clone; user said \"its perfect\""
metadata:
  node_type: memory
  type: project
  originSessionId: b3dc8f1f-c2dc-4cd2-a90c-bf842dc127de
  modified: 2026-10-04T08:37:00.553Z
---

On 2026-10-04 the user swapped `ref_video.mp4` for a new reference: a Hindi system-design reel by @engineeringdigest.in (720×1280, 157 s). The reference is effectively voice-only (bed and SFX about 40 dB under the voice). Its look:
- near-black stage with a single #0A84FF accent
- dot-matrix particle titles
- dark UI cards joined by dotted lines with moving blue request dots
- corner-bracket frames and timelines
- a token bucket full of white balls

The user asked for the same topic and motion in English, with the "elevenlabs voice via our qwen model" (`src/voices/elevenlabs.wav` = Brian, Qwen3 Base clone). Instead of a 2:30 reel they chose a **complete 16:9 long video**: 10 sections, 5:40. They picked a "System design interview" hook over the "10–15 LPA" one. They approved script v1 unchanged, and called the S1–S4 look preview "perfect".

**Where things are:**
- Project: `src/hyperframes/videos/rate-limiter-explained`
- Script: `input/rate-limiter-explained/script.txt`
- Output: `output/rate-limiter-explained/` (mp4, upload kit with chapters, 4 landscape thumbnails)

**Pipeline that worked** (reuse it for future explainers):
- `build/voice.py`: Qwen Base in-process with the b5879fc43a params. Segments are cached per sentence group and re-rolled automatically when the duration is off. It took about 25 min for 5.5 min of speech on 8 GB.
- `build/words.py`: whisper word times per section.
- `build/src/*.html`: sections with `RL.cues(WORDS)` phrase lookups, so cues survive a regenerated voice.
- `build/kit.{css,js}`, inlined by `assemble.py`:
  - canvas dot-matrix `Particles` drawn from one proxy-clock tween (seek-safe)
  - `flights`, `bucket`, `keys`
- `build/sfx.py`: `<!--@SFX-->` cue lists, resolved from the same words, mixed into one stem per section.

**Shorts derived from it (2026-10-04):**
- The user approved the long video ("amazing") and asked for 2 Shorts, each around 1–2 min, that end by pointing to the long video. They approve scripts first, then the build.
- They rejected a "fixed window bug" angle for Short 1. They wanted the reference's own story told simply instead: login brute force → limiter/429 → counter → edge bug → token bucket → Redis.
- Shipped:
  - `rate-limiter-core-short` (1:43)
  - `rate-limiter-redis-short` (1:08): 10 servers → Redis → race condition → Lua → Retry-After
- Both are 1080×1920 projects whose build is copied from the long video, with kit/assemble swapped to portrait.
- The end card uses the long video's real thumbnail with a play button and "linked below".
- 4 vertical thumbnails each are in `src/hyperframes/thumbnails/rate-limiter-shorts/`.

**Why:** they want the reference's production quality on evergreen system-design topics, in English.

**How to apply:** copy the motion language only, never the reference's audio, wording or handle. Watermark `@codenik`. Start from this project for the next system-design explainer. See [[claude-code-mods-longform]] and [[voice-tts-tooling]].
