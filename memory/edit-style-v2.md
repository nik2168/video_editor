---
name: edit-style-v2
description: "2026-10-19 Code Nik Edit v2 — user said our videos look \"HyperFrames default\"; rules from Fireship/Jeff Su/Better Stack/Rogi research (real assets fill frame, 3–5 s shots, moving camera, big type, annotations, stickers + rare memes); look A dark vs B paper pending pick"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 84c1d26b-9da7-4559-9c7b-7b15f8ddb87a
  modified: 2026-10-19T15:41:52.128Z
---

**PARTLY SUPERSEDED:** SFX are sparse and soft now ([[soft-sfx-preference]]), and Code Nik's look moved on ([[rules-code-nik]]). Shot grammar (real assets, 3–5 s shots) still applies.


On 2026-10-19 the user said our Shorts and videos "look like hyperframe default" and asked them to look "edited via an actual editor", the way channels with good audiences look.

The research compared stills and cuts per minute from Fireship, Better Stack, Jeff Su, Shade of Code, Prof Korupt and Rogi against our B0 render.
- **Ours:** wireframe boxes on about 30% of a black frame, 14–20 px grey mono text, a static camera, **0 hard cuts/min**.
- **Fireship:** 10 cuts/min, with real media filling 60–90% of the frame.
- **Jeff Su:** 6 cuts/min. **Prof Korupt:** 5 cuts/min.

Fireship's editor job post says "source and assemble media, animate keyframes for faceless content". The look comes from the grammar, not the editing app.

**Why:** the frame should read instantly, like a real edit, which fits the earlier lessons in [[shorts-natural-edit-style]].

**How to apply** (every video):
- Shots are 3–5 s each, about 12–15 visual changes a minute, cut on the voice's words. Storyboards list shots, not scenes.
- Every shot has a real asset filling at least 60% of the frame:
  - docs and pricing captures ([[real-page-captures]])
  - tmux terminal captures
  - real logos
  - real data
- The camera always moves: a slow push, plus punch-ins on the line being read.
- Inter 900 for headlines (96–140 px) and labels of at least 36 px, with at most 6 words on screen. Mono only inside real UI.
- Annotations go on real things: a yellow highlighter sweep, hand-drawn rings and arrows, a red ✕ stamp, a 👉 pointer.
- The user's choice on personality: emoji and reaction stickers always, plus 1–2 meme or GIF beats per video (under 3 s each, transformed), and no movie clips.
- Sound: a whoosh on every cut, a pop on stickers, a tick on counts.
- Registry pieces to use instead of hand-building:

| Need | Pieces |
|---|---|
| highlight | marker-highlight, inline-highlight |
| arrows / annotation | hw-arrow, cursor-annotate, yt-circle-pointer |
| focus | yt-feather-highlight, ui-focus-zoom |
| camera | yt-camera-move, camera-shake |
| cuts | whip-pan-cut, cut-the-curve |
| numbers | headline-slam |
| pointer | oversized-cursor |
| framing | browser-device-stage, comparison-split |

- Two candidate looks:
  - **A, dark editor:** #0d1117 with a dot grid, white Inter 900, yellow and red accents.
  - **B, paper editor (Rogi style):** #EDE4DA paper, bold black serif kinetic words, full-bleed footage.
- **The user picked B, the paper editor (2026-10-19)**, after watching both 11.6 s style tests. Use B for long-form from now on: paper #EDE4DA, Charter bold headlines, real dark UI (terminal, docs) as framed cards, a yellow underline-highlight, red ✕ and ring.

Related: [[channel-strategy]], [[macos-lane]].

**Build notes (prompt-caching s1 style test, 2026-10-19):**
- Project: `src/hyperframes/videos/prompt-caching-explained/`. The previews are `output/prompt-caching-explained/style-test-{a,b}.mp4` (11.6 s).
- One source file with `data-look="a|b"`. Flip that attribute in `compositions/s1-hook.html` to render the other look.
- New reusable build tools:
  - `build/ansi.py`: turns a tmux `capture-pane -e` into HTML lines. `--drop` removes private rows (the session path and the "% of weekly limit" notice).
  - `build/capture.cjs`: real page tables at high DPR. `--list` shows the tables, then clip by text.
  - `assemble.py` supports `/*@FILE:path*/[]` to inline JSON.
- Gotchas:
  - The block-character Clawd renders as a blob in web fonts. Swap in `assets/logos/clawd.svg` (traced; a copy is in `backup/claude-mods-short`).
  - JetBrains Mono has no "❯", so wrap it in a Menlo span.
  - The registry components (marker-highlight, headline-slam, …) are sub-comps with green/blue/violet tokens. Copy their mechanics into the section instead: dash-drawn rings, a 1.7→1 slam with a 3-frame shake, a whip-in of x 140 + blur 10 → 0 in 0.18 s.
  - **Cut metric:** whip-in cuts on a shared dark background score only 0.10–0.20 in ffmpeg `scene`. Count our cuts with threshold 0.1 (or from the shot list), not the 0.3 used on the references.

**Story videos (2026-10-24):** story long-forms follow the `/story-mode` skill ([[story-mode]]): the black Fireship-style canvas, no running captions, memes and subject quote clips per its rules. Paper B stays for "Clearly Explained" explainers.
- Movie and TV reaction clips (3 s or less, silent; GIPHY via `src/tools/fetch_video_memes.py`) stay allowed everywhere. A Content ID claim is a revenue share, not a strike.
- The old charcoal + word-caption story look is archived in `.claude/old_skills/story-longform-v1/`.
