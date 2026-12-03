---
name: macbook-proled-short
description: "2026-10-29 46.6 s news Short on MacBook Pro PROLED XDR (touch + Dynamic Island) — dark-grey variant of the GPS ref style, personal_bold_voice, Apple promo clips, no music"
metadata:
  node_type: memory
  type: project
  originSessionId: 6da12e03-ee70-4b7b-b4b5-5dac4a60760e
  modified: 2026-10-29T03:41:40.328Z
---

2026-10-29: output/macbook-proled/macbook-proled.mp4 (46.6 s, 9:16, −14 LUFS), with thumbnail.png and macbook-proled.upload.txt. Rendered but not uploaded; the user hasn't listened to it yet. Apple announced the product on 2026-10-28 (M5 Pro/Max, tandem OLED, $2,899, India ₹3,49,900, ships 11-06).

The user's choices for this one:
- Voice: **personal_bold_voice** (src/assets/voices/, Qwen clone) is the user's chosen voice now, replacing the old Brian/Russell ones. Command: `make clone VOICE=personal_bold_voice MODEL=qwen TEXT_FILE=… NAME=…`, then `pro_voice.py --no-denoise --amount 0.8`.
- No background music in this format.
- Use real demo shots: download the official promo videos with `uvx yt-dlp --js-runtimes node`. A plain WebSearch can show only stale rumor pages, so check apple.com directly. The user cancelled one fetch mid-run, which didn't mean "don't fetch".

**How to apply:** this build.py/template.tpl is the dark "product news" variant of [[ref-style-gps-short]]:
- dark radial grey bg on #cam (it must sit on #cam, because the transform isolates it and `mix-blend-mode:lighten` blends black-bg footage into the bg)
- framed clips (`.subj.frame`) for footage with a busy background
- grayscale cutouts for the past
- one orange accent (#f56300)
- spec chips, touch ripples, an animated Dynamic Island prop inside a `.zoom` wrapper

Gotchas:
- `<video>` elements need an id or they render frozen.
- Ripple fromTo needs `immediateRender:false`, or the rings show at frame 0.
- Don't animate margins; lint fails. Use xPercent/y instead.
- In zsh, split a flags variable with `${=enc}`.

Related: [[voice-tts-tooling]], [[shorts-hooks-no-music]]

**v2 (same day, separate folder output/macbook-proled-v2/, the original left untouched at the user's request):** 39.7 s.
- Faster voice using the long-form settings: the ai-bubble-pop build/voice.py loaded via the voice/v2.py wrapper, with GROUP 220, GAP 0.1 and atempo 1.1. "Slightly faster, like our recent long video" means these settings.
- New ending CTA: "would you actually prefer a touch MacBook? Tell me in the comments."
- Fix: a chip shown within 0.34 s of its scene cut used to linger into the next scene; it's now hidden at max(out, start + 0.34).
- When the user asks for a refinement, make a new version folder and leave the original as it is.
