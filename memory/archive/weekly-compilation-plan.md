---
name: weekly-compilation-plan
description: "2026-11-14 user plan — every 4–6 days a 16:9 long video of that week's 4–6 Tropical Nik Shorts, chained by in-world camera transitions; tracked in output/rushborn-compilation-N/TRACKER.md"
metadata:
  node_type: memory
  type: project
  originSessionId: fd955bb1-a41a-4b4f-9768-baa809c54331
  modified: 2026-11-14T08:19:43.812Z
---

User's plan (11-14): Shorts go out first. Every 4–6 days a long 16:9 video combines that week's 4–6 Shorts. Each Short gets a 16:9 version, and each new part OPENS with a smooth camera transition that starts on the previous part's exact last frame. Example: car-lightning's 7 s bridge starts on the cat Short's banner frame, turns to day with rain, and glides past the van to the road. Parts are merged at the end (or front) as the week goes, and kept in a separate folder per compilation.

**Why:** reuse the Shorts for a weekly long upload with little extra effort, but it should feel like one continuous world, not a stopwatch cut (that was compilation #1, see [[rushborn-compilation]]).

**How to apply:**
- Build every new Tropical Nik Short 16:9-ready: a LAND switch, same vertical FOV, and a `data-bridge` lead-in from the previous part's last frame. Reuse car-lightning `build/mk-land.py` and the `main.js` bridge pattern: fade the old look out and the new in, CatmullRom camera from the old final camera.
- Keep `output/rushborn-compilation-N/TRACKER.md` up to date (parts, sources, transitions, status). Compilation #2 started 11-14 with cat-righting + car-lightning.
- The Short itself is rendered NATIVE 9:16. The user agreed a crop from 16:9 is too soft. 16:9 is the compilation part.

See [[car-lightning-short]], [[cat-righting-short]].
