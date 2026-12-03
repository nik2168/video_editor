---
name: code-intro
description: "CODE; original channel intro (2026-11-02): brand B&W terminal concept, self-composed 112.5 BPM score, project + gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: c17bb72d-5185-4e26-9ca0-86ad17e17970
  modified: 2026-11-02T11:22:40.533Z
---

2026-11-02: the user asked for an original intro "from scratch" (their CODE^ remake, [[code-ident]], stays as is). Built `src/hyperframes/videos/code-intro/` (moved 2026-11-07 to root `intro/code-intro/`, render `intro/code-intro.mp4`) (6.4 s, 1080p30, −15.8 LUFS) plus `code-intro_beat.wav`. Awaiting the user's listen.

- **Concept:** BOOT → DECODE → COMPILE. `$ ./code` types out, then a barrage of giant symbols `{ } => </> && != #` with inverts. Next, 4 keycap slots scramble and lock C, O, D, E one per beat, with band glitch and code rain behind them. One 16th of black, then the drop on `CODE;`, with `// nik` typed under it and the `;` winking into `;)` (the brand's "subscribe ;)").
- **Look:** brand-only: ink #0b0b0b / paper #ECE9E6, JetBrains Mono (woff2 in assets/fonts), hard offset outline echo through `.ec::after` with `--off`, tweened by GSAP.
- **Grid:** 112.5 BPM, so a 16th is exactly 4 frames at 30 fps. Both the picture (`T(u)`) and `build/beat.py` place events in 16th units.
- **Text effects:** typing, scramble, rain and glitch bands are all drawn by ONE driver tween's onUpdate (`draw(u)`). Pure function of time, seek-safe.
- **Score:** `build/beat.py` (numpy/scipy/pedalboard) is composed in F minor:
  - synthesized: boot sweep, hum, hats, FM chirps per symbol, square arp whose filter opens 450 Hz → 7 kHz as letters decode, a 32nd stutter, riser, a one-16th silence, then 808 drop, crash, Fm9 pad and wink bloop
  - real CC0: kick, clap, snare and impact from the sfx-library; uisfx mechanical press/snap as keystrokes and keycap locks
  - stems in build/stems
- **Gotchas:**
  - `white-space:pre` on a container with indented child markup blows up its width.
  - `-webkit-text-stroke: currentColor` on `color:transparent` is invisible.
  - The template-literal querySelector lint error.
  - Occlusion flags must sit on the occluded text elements themselves (rain columns).
- **Dark variant (user feedback 2026-11-02):** the full-screen paper frames flashed and were hard on the eyes. `intro/code-intro-dark/` → `intro/code-intro-dark.mp4` (moved 2026-11-07) keeps everything dark: barrage alternates solid glyphs on ink with hollow glyphs on #171717, keycaps are dark with light outlines, and the lockup is light text on ink. Measured: peak mean luminance 0.77 → 0.13, ≥10% luminance jumps 12 → 1, worst 1 s flashes 3 → 0. Default to no full-screen light inverts in future motion work.
- **Light variant (user 2026-11-10):** paper-mode / light-theme videos use a WHITE intro: `input/intro/code-intro-light/` → `input/intro/code-intro-light.mp4` (copy of the dark no-flash version with ink/paper swapped: bg #faf9f7, ink #141210). Place it after the cold open (sakura-model-compare: after ch01, before "So I gave each…").
