---
name: 3d-kit
description: Shared 3D kit + /3d-kit-skill skill (2026-11-25) replacing copy-the-last-project; chunked renderer, range re-render, smoke test; measured speed facts
metadata:
  type: project
---

src/hyperframes/kits/3d-kit (new.sh, smoke.cjs, grab.cjs, render.cjs preview|final [--range a b] [--resume], freeze.sh, heavy.sh, fetch.py, voice.py, captions.py, js/) + .claude/skills/3d-kit-skill. Start every 3D video there.

**Why:** audit of 11-16..25 sessions: Charkhi (new world) ~8 h vs Jupiter 2.75 h; time goes to building before look/voice approval, note rounds, full re-renders (Jupiter: 20 min for one bad frame).
**Measured (M1 8 GB):** Three.js draw scales with sub-frames, screenshot ~50 ms/frame fixed, x264 medium crf 14 = 47 CPU-s per 2 s (now veryfast crf 16), 2 parallel pages no sign of gain (unfinished test). Kit vs old on Jupiter: 10 s 60 fps 222 -> 119 s; 4 s 30 fps 27 -> 22 s (both include ~6 s load); Mac speed varies run to run.
**How to apply:** tests of speed/looks = 3-4 s at 30 fps, not long 60 fps clips (user 11-25). Heavy assets still live in time-freeze (kit links to it): don't delete that folder; moving them needs the user's OK. See [[delegation-by-model]], [[no-parallel-ml-jobs]].
User 11-25: motion blur removed entirely from the kit (looked identical on Jupiter; 20->15 s park, 36->18 s fall, 4 s clips); KEEP depth of field. A command the user stops may already have run: check files before saying nothing changed.
