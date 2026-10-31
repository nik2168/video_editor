# SD motion playbook

This doc says which motion move to use for each beat of a System Design episode, and where each move comes from. It was written 2026-10-21 to fix the "looks like the HyperFrames defaults" problem (static camera, long holds; see the edit-style-v2 memory). The target is **at least 10 visual changes per minute**.

What goes in each episode: [system-design-syllabus.md](system-design-syllabus.md). How episodes are built: [system-design-series.md](system-design-series.md).

## Moves in the kit (`src/hyperframes/kits/system-design/kit.{js,css}`)

| Move | Call | Origin |
|---|---|---|
| **Camera** (follow the request) | `const cam = RL.camera(tl, root.querySelector(".rl-world")); cam.go(t, [x, y], zoom, dur); cam.home(t)` | HF blueprint `camera-journey` |
| **Shutter snap** (card slams in, tilted) | `A.snap(sel, t, tilt)` | reel `/shutter-strike` |
| **Strike-through** (idea dismissed) | `A.strike(sel, t)` | reel `/shutter-strike`, explainer-video A15 Strike-Dismiss |
| **Glass metric chart** | `const c = RL.glassChart(el, { name, sub, pts }); S.bind(t => c(p, "94%"))` | reel `/liquid-glass-graph`, explainer-video G2 Line-Draw + D4 glass |
| **Match cut** (box becomes next scene) | `RL.matchCut(tl, smallEl, bigEl, t, dur)` | reel `/match-cut`, explainer-video F4 |
| Dot-matrix titles | `P.add({ text, ... })` | already in the kit (reel `/screen-push-digital` look) |
| Request dots, dotted links | `RL.flights`, `RL.dotline` | already in the kit |

**Gotchas:**
- `matchCut`: both elements need the same parent and absolute positioning.
- GSAP `fromTo` only animates the properties listed in its *to* object, so an opacity set only in *from* is ignored.

**Test clip:** a 25 s demo of all four moves on one request-path diagram. The source is the `src.tmpl` that sits next to it in the session scratchpad (build it into `index.html` by inlining the kit). `hyperframes check` passes; the overflow notes are expected, because the camera zooms past the frame edge.

## Beat → move map (the 8-beat episode arc)

| Beat | Move | Notes |
|---|---|---|
| 1. Hook | dot-matrix title, then `zoom-out-workspace-reveal` (start tight on one failing box, pull back to the whole system) | HF blueprint |
| 2. Real problem | `dataviz-countup` numbers + glass chart going the wrong way (p99 climbing) | `RL.glassChart` with rising pts, red `color` |
| 3. Concept / metaphor | `match cut` from the metaphor object into the real component (librarian desk → cache box) | `RL.matchCut` |
| 4. Naive version | `camera` follows one request hop by hop; zoom 1.6–1.8, 0.7–0.9 s moves | `RL.camera` + `RL.flights` |
| 5. Where it breaks | `A.snap` the naive ideas, then `A.strike` each one as the voice rejects it | cue each strike to a word |
| 6. Better approaches | `comparison-split` (two lanes side by side), one glass chart per approach | HF blueprint |
| 7. Going distributed | `spatial-pan-stations`: one wide diagram, the camera pans server to server | `cam.go` chain |
| 8. Recap | `grid-card-assemble` checklist; series end card with a grid of episode tiles (the reel's `/stack`) | `A.stagger` |

**Rhythm:**
- Hold any one framing for no more than 3–5 s.
- Every `cam.go` counts as a cut.
- Return home before a scene swap.

## Where else to look (ranked)

1. **Installed HyperFrames skills** (`~/.claude/skills/`):
   - `hyperframes-animation` blueprints: `camera-journey`, `spatial-pan-stations`, `zoom-out-workspace-reveal`, `comparison-split`, `dataviz-countup`, `constellation-hub` (load balancer hub), `grid-card-assemble`
   - `hyperframes-keyframes` for punch-ins
   - `hyperframes-registry` (~400 blocks)
2. **[JagZ999/explainer-video](https://github.com/JagZ999/explainer-video)** (MIT). Its `skills/motion-graphics/PLATTER.md` is a catalog of about 56 named moves.
   - Next candidates to port: C1 Ring Ripples (fan-out / broadcast), B5 Neon Path + Travellers (data flow), G3 Counter-Tick, F2 Iris Reveal, A16 Cipher-Slot (hashing a key), B7 grain overlay.
   - Its render-safety rule matches ours: no `filter: blur` or `backdrop-filter`, so fake the glass with gradients.
3. **Manim skills** ([yusuke710/manim-skill](https://github.com/yusuke710/manim-skill), `affaan-m/ecc manim-video`). This is 3Blue1Brown-style animation in Python. Borrow ideas only, for math-heavy beats (hash ring, quorum overlap, B-tree vs LSM).
4. **Skipped:**
   - Charlie Hills' 20/21 effect packs: email-gated, and they're presenter-footage VFX.
   - The source reel (`Video-41230.mp4`): talking-head effects whose skill names aren't published.
   - ByteByteGo: reportedly After Effects (unverified).
