---
name: no-parallel-ml-jobs
description: 2026-10-19 the Mac overheated and froze (user had to restart) because I ran 7 Whisper medium.en transcribes in parallel; heavy ML jobs (Whisper, Qwen, enhance, renders) strictly one at a time
metadata:
  type: feedback
---

On 2026-10-19 the user's MacBook got "super hot and totally unusable" and had to be restarted. The cause was my command that launched **7 `hyperframes transcribe -m medium.en` jobs at once** (`… &` in a loop, then `wait`). Each job loads about 1.5 GB of model, which is about 10 GB on an 8 GB M1, with full CPU on every core and swap thrash.

**Why:** the machine has 8 GB of RAM. Heavy ML or render work in parallel makes it unusable and hot, and the user needs the Mac to stay usable.

**How to apply:**
- Run Whisper (any model), Qwen/MLX TTS, Resemble Enhance and DeepFilterNet strictly **one process at a time**, in a sequential loop, never with `&`.
- Never overlap two heavy jobs. A render with `-w` above 2 also counts as heavy, so use `-w 2` at most and don't render during voice or transcription.
- Light jobs are fine to parallelise: curl, yt-dlp metadata, small ffmpeg frame grabs.
- Before a batch, check `top -l 1 -o mem` and `sysctl vm.swapusage`.

Related: [[voice-tts-tooling]].
