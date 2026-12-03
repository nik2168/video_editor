---
name: youtube-hyperframes-workflow
description: User makes Code Nik YouTube videos/Shorts in ~/Documents/video_editor with HyperFrames + Remotion; workspace layout, house style, script tone, voice pipeline
metadata:
  node_type: memory
  type: project
  originSessionId: 1c89d532-9b69-4132-bdef-bd10b7bd6828
  modified: 2026-09-30T08:57:55.961Z
---

- **Channel:** "Code Nik" (@codenik; bio "I try random tech stuff and occasionally break it."). Its identity is black & white: off-white #ECE9E6 banner with black mono "subscribe ;)" and a hoodie-silhouette avatar.
- **Videos so far:**
  - `hyperframes-short` (HyperFrames, mint style, 2026-09-27)
  - `jev-short` (Remotion, 69 s, 2026-09-27)
  - `opus-5-5-short` (HyperFrames, style-lab 06 "100 Seconds", 39.8 s, 2026-09-28): the user asked for HyperFrames and wrote their own script. Scenes are in `src/hyperframes/videos/opus-5-5-short/compositions/` (bar charts, scoreboard, terminal card are reusable).
  - `claude-statusline-short` (HyperFrames, 38.6 s, 2026-09-29): the Claude Code `/statusline` demo from the user's own recording, voice memo, and screenshots. It mixes the looks of video 1 and video 6 and uses the new natural edit rules in [[shorts-natural-edit-style]]. The CLI pin was bumped to 0.8.92 for this project only.
  - `safari-extension-short` (HyperFrames, same 06 style, 38.0 s, 2026-09-28): macOS 27 Safari "Describe Extension" demo. The user **likes the 06 style best** and now supplies their own screen recording plus a voice memo. The layout is motion-graphics intro → a punched-in demo of their recording → CTA. `compositions/s4-demo.html` is a reusable template: speed-ramped `<video>` clips inside a camera wrapper, a `cam(z,cx,cy)` punch-in helper, overlays drawn in source pixels, step chips, and keyword captions.
  - `sonnet-5-5-short` (HyperFrames, 37.3 s, 2026-09-30): Sonnet 5.5 vs Opus 5.5 / Fable 5.1 / GPT-6 Astra. The user wrote their own script and supplied one screenshot of a comparison table. Built on the statusline Short's camera code in a paper palette. Every shot is a real page: the user's table, AA's chart, Claude pricing docs, OpenAI's pricing card. See [[real-page-captures]].
- **Voice memos** land on `~/Desktop` with Voice Memos location names (e.g. "Kahnarwas Road 2.m4a"), or get dropped into `input/`. Rename the file to `input/<slug>/audio.m4a`. The user wants silences cut, and voice-clean's tighten step does that (45.7 s → 37.2 s).
- Whisper puts words that follow a pause about 0.3 s early. Anchor cuts on `silencedetect` onsets of `-tight.wav` instead.
- **Topic picks (2026-09-28 feedback):** news must be 1–2 days old (they rejected a 7-day-old story), and Shorts should be **30–40 s**. They like benchmark/price comparisons with graphs from trusted sources (Anthropic, Artificial Analysis), each labelled on screen.
- **Audio kit (HyperFrames):**
  - Subtle pops are synthesized with ffmpeg (`pop-soft/hi/lo`, `bubble`, `tick` in the opus project's `assets/sfx/`), plus the bundled Pixabay SFX.
  - The music bed is "Voxel Revolution" (Kevin MacLeod, CC BY 4.0) at about −27 LUFS with `data-volume` 1.26, which puts it roughly 12 dB under the voice. The user wanted it louder than Chill Wave's 17 dB.
  - `carve.mjs` adds a level lane (fx.n5.gain) of about −10 dB that buries the bed. Drop that lane and keep the EQ dips.
- **voice-clean `--enhance` gets OOM-killed** if transcription or another heavy job runs at the same time. Run it alone.
  - The Mac has 8 GB. With the user's Android emulator and Cursor open, swap filled up (14/15 GB) on 2026-09-30. Enhance then sat in state U at about 11% CPU for 15+ minutes with an empty `e_out`.
  - The user said to stop enhance if it isn't past 70%. Since there's no progress readout, check `vm.swapusage` first. If enhance stalls, kill it and run `voice-clean.sh … --studio` without `--enhance`, which takes about 7 s. (historical: enhance was removed 2026-10-20)
- **Every video ships** `output/<slug>/`: `<slug>.mp4`, `<slug>.upload.txt`, and **4 different vertical thumbnail designs as PNG only** (`thumbnail-1-<idea>.png` … `thumbnail-4-<idea>.png`, 1080x1920). Each has different words and a different layout so the user can pick one. Since 2026-09-29 there are no landscape or JPG versions; for Shorts they only want vertical. Sources live in `src/hyperframes/thumbnails/<slug>/t1-…/`…`t4-…/`. The upload kit is plain text with ==== section headers and real line breaks, never JSON: the user pastes blocks straight into YouTube, and JSON `\n` escapes broke that.
  - **Thumbnail look (2026-09-30):** the user rejected light paper thumbnails. They want the dark style of the safari-extension-short vertical thumbnail:
    - #0d1117 with a colour glow and a 64 px grid
    - huge Inter 900 white type with an orange second colour
    - a tilted yellow #ffd400 tag and a yellow-bordered pill
    - a tilted real-UI card with a glowing yellow ring
    - a tilted app icon with glow, and hard black shadows

    Put the product name as the title on top.
    Exception (2026-09-30): a launch-film style video gets launch-theme thumbnails instead (paper/brand gradient, orbs, white cards, black pills); see [[reference-style-recreation]]. The template is `src/hyperframes/thumbnails/sonnet-5-5-short/d1-sonnet-vs` (title plus comparison tiles, the one they asked for); d2–d4 there are variants in the same language.
- **Layout (see README):**
  - `input/<slug>/` holds raw user files. The user may use any folder name (e.g. `input/Jev`); rename it to the kebab slug.
  - `src/hyperframes/{templates,videos,thumbnails}`.
  - `src/remotion/`: one app. Videos go in `src/videos/<slug>/`, assets in `public/<slug>/`, plus `scripts/stills.mjs` and `scripts/transcript-to-captions.mjs`.
  - `src/tools/`: `voice-clean.sh [--pro]`, `master-loudness.sh`.
- **House style since Short #2: Terminal Minimal** (style-lab sample 01; the user picked it from `style-lab.html`). Reusable kit in `src/remotion/src/templates/terminal/`: paper #ece9e6, black lowercase JetBrains Mono, typewriter + block cursor, inverted-word captions, hard-offset shadows, `;)` asides.
- **Script tone:** the user rejected a Fireship-style jokey voice. They want a simple "teacher explaining to a student" tone with complete, easy sentences, one analogy plus one concrete example, and about 60 s when explaining. They may rewrite the script themselves; use their wording.

**Why:** they want viral-quality Shorts built from their own voice, in a channel look that matches the minimal black and white branding.

**How to apply:**
- Draft the script first and get approval. The user then records and drops the audio (plus screenshots) in `input/`.
- Build Remotion scenes anchored on transcript words (see `src/remotion/src/videos/jev-short/timing.ts`).
- Label vendor numbers as "their claim".
- Once inputs are in, build and render without extra approval rounds.

**Voice:**
- MacBook mic: noisy and boomy.
- Pipeline, as of 2026-09-27:
  1. `src/tools/voice-clean.sh <in> <out> [--no-tighten] --pro`: DFN on the raw take (`-a 50`) → tighten → de-ess → −16 LUFS clean file, plus `-pro.wav` (EQ measured per voice, compressor, −14 LUFS). Resemble/`--enhance` and `--studio` were removed 2026-10-20.
  2. `npx hyperframes transcribe` on `-tight.wav`, then fix mishearings (e.g. "Jio"→Jev, "Typesave"→TypeSafe).
  3. Render, then `src/tools/master-loudness.sh` to −14 LUFS.
- The user asked for background music in tech-video style, copyright-free.
  - Used Kevin MacLeod "Chill Wave" (incompetech, CC BY 4.0; the attribution goes in the description).
  - Mixed at −33 LUFS (about 17 dB under the voice), with 300 Hz / 2.5 kHz / 5 kHz carved out.
  - There's still no HeyGen / MusicGen source.
- The user wants real brand logos (e.g. ChatGPT) animated when a product is mentioned, and no text-only first 3–4 s. Use `src/remotion/src/templates/logos/` (Simple Icons, CC0 paths).
- **For Apple apps and OS versions, they want the actual full-color icon, not a Simple Icons glyph** (asked 2026-09-28).
  - App icons: render the Liquid Glass icon with a small Swift script calling `NSWorkspace.shared.icon(forFile:)`. Point it at the real bundle (Safari is `/System/Cryptexes/App/System/Applications/Safari.app`, because `/Applications/Safari.app` is a symlink and gets an alias badge). Crop the 10% padding.
  - OS icons (e.g. the gold macOS 27 "27"): pull them from the App Store "What's new" story hero on mzstatic, requesting it at `/1500x2000sr-100.png`, then mask the rounded corners with ffmpeg geq. The apple.com og image is only about 200 px.
- `npx eslint src` hangs in `src/remotion` (it pinned the CPU for more than 5 minutes). Use `npx tsc --noEmit` for checks.
