---
name: claude-code-mods-longform
description: "First long-form video (2026-10-03) \"Claude Code Mods explained\", 16:9, 8 sections built from the user's screen recordings + Qwen-cloned voice; how the build is wired"
metadata:
  node_type: memory
  type: project
  originSessionId: 813b0b7b-66a6-436c-a144-8406334656a8
  modified: 2026-10-03T16:57:45.318Z
---

Code Nik's **first long-form video**, `claude-code-mods-explained` (HyperFrames, 1920x1080, ~2:14, completed 2026-10-03). The user chose it because the 35 s [[claude-mods-short]] got 700+ views, mostly from searches for "claude code mods".

- **Reference style:** Fireship "C in 100 Seconds" (clips + one meme cut, real UI, fast cuts).
- **Script v3** is at `input/claude-code-mods-explained/script.txt`. Sections:
  1. hook
  2. how mods work (guard at a door)
  3. mod 1 Task Progress (the user's own mod, "made with one prompt")
  4. mod 2 Blast Radius, with the install shown here
  5. mod 3 Replay Theater + /diff is a built-in mod
  6. build your own (last-turn-stats)
  7. safety (not sandboxed + `claude plugin validate`)
  8. outro
- **Recordings:** the user recorded r1–r6 (`input/.../rec/`, README lists what each shows) and copied both mods to `input/.../mods/`.
- **Voice:** Qwen3 Clone through the playground API (`POST /api/generate` on :8000) with the exact params and postfx of the approved hook take `6cd6a9301f`: ref `nikhils-personal-voice.wav`, temp 0.9, rep penalty 1.5, segment gap 200, denoise + enhance, −16 LUFS.
  - One take per section, about 3–5 min each on 8 GB, with heavy swap.
  - The user had already generated the hook take themselves. When they say they made one, find it in `src/tools/tts-playground/out/` via `history.jsonl` instead of regenerating it.
- **Build:**
  - `build/sections.json` + `build/assemble.py` write `index.html`, with the sections back to back and one looped music bed (`build/music.sh <sec>`).
  - Each section sub-composition carries its own voice and SFX `<audio>`, with local times. Lint's `nested_media_start_basis_ambiguous` and `duplicate_audio_track` warnings are false positives here.
  - `build/cut.py src out a:b:speed …` cuts speed-ramped demo clips.
  - Each demo shot uses a camera wrapper. `cam(z,cx,cy)` is clamped to the frame edges; the boxes live in recording pixels so they ride the camera.
  - Keep `cx ≤ 960/z` on left-aligned terminal text, or the start of the line gets cropped.
- **Output:** `output/claude-code-mods-explained/` holds the mp4 and the upload kit with chapters.

**Why:** grow search traffic from the one topic that worked, in a longer format.

**How to apply:** for future long-form videos, reuse this pipeline: user recordings → timing map via probes and contact sheets → cut.py → section sub-comps → assemble.py. Long-form thumbnails are landscape 1280x720 (the Shorts rule of vertical-only doesn't apply).
