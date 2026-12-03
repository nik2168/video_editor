---
name: kimi-k3-1-pro-longform
description: "2026-10-24 first The Tech Report (story-mode) video, Kimi K3.1 Pro first look + cyber-cut twist, 7:17; promo footage only; full build + thumbs + upload kit; render/QA status inside"
metadata:
  node_type: memory
  type: project
  originSessionId: 3dd58dbd-17fa-4792-9501-a288f33d2f9c
  modified: 2026-10-23T19:50:36.535Z
---

On 2026-10-24 the user asked for a fast reactive long-form plus 1 Short on Kimi K3.1 Pro (Moonshot, launched Fri 23 Oct 2026). The user said: "golden chance, we are early".
- **Reference:** Fireship's GPT-6 Astra video (FluKUJyeYD8).
- **Script:** the user approved script v1 ("its perfect"). Then, mid-build, they chose to **adopt The Tech Report (story-mode skill) fully**: our ident and sign-off, no Fireship catchphrases, black canvas, no burned-in captions (SRT CC track instead).
- **Footage:** no Kimi account, so all product footage comes from the official promo, credited on screen.

**Files:**
- `input/kimi-k3-1-pro/`: facts.md, promo-map.md, script.txt v1.1
- the project at `src/hyperframes/videos/kimi-k3-1-pro/`
- `output/kimi-k3-1-pro/`: kimi-k3-1-pro.mp4, the .en.srt, the upload.txt, and thumbnail-t1/t2/t3

**Built here and now in the shared kit** (`kits/story`, stage class "sm"):
- the ident type, label classes, arw arrows, pt pointer, plain co cutouts
- pv promo clips (`data-media-start`)
- the fonts in `kits/story/fonts/`

**Project build tools:**
- capture.cjs knobs: HIDE, CSS, KEEP, SETTLE; matching uses textContent on visible elements only
- `build/srt.py` (medium.en words + a FIX map)
- music.py: Digital Lemonade, dipped for the ident

**Gotchas:**
- Whisper small mishears cues. Check with medium.en and use cue words both models agree on.
- Qwen kept saying "math" as "map"/"mass" and "solved" as "sold". Those words were reworded to "calculations" and "passed".
- Meme clips shorter than their mm shot leave blank frames, so loop them.
- The full render needs `HF_CAPTURE_PARALLEL_STREAM=true` at -w 2. Disk capture wanted 27 GB.
- yt-dlp searches were bot-blocked on 10-24.

**Thumbnail faces used:** the promo dragon, Oprah cutout, and the promo retro PC. Don't reuse them back to back.

Honesty rules: benchmarks are "Moonshot's own numbers"; the July distillation/chips claims are "accused, no public evidence"; the sandbox was misconfigured and the model attacked nothing.

**Done 2026-10-24:** master `output/kimi-k3-1-pro/kimi-k3-1-pro.mp4` (7:17, −14 LUFS). study.py: 12.5 cuts/min, 20.5 changes/min, median shot 2.6 s, all in the Fireship range; the longest static is the end card.

**Short done 2026-10-24:** `output/kimi-k3-1-pro-short/` (50.8 s, 9:16, project `videos/kimi-k3-1-pro-short`). Voice is cut from the approved long-form takes by `build/splice.py`: cut in RMS silence, because Whisper word ends leak the next word. Kit additions: `window.STORY_CAPS` (running captions in story mode, for Shorts) and `pvx` (crop position for 16:9 promo footage in 9:16). The upload kit needs the long-form link pasted in.

**Next:** the user listens, picks a title/thumbnail pair (recommended: #1 + t1), uploads ASAP, then 1 Short (likely the cyber-cut twist).

Related: [[story-mode]], [[story-videos-log]], [[natural-spoken-scripts]].
