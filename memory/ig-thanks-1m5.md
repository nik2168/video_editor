---
name: ig-thanks-1m5
description: 2026-11-21 IG milestone thank-you (1.5M views on giant-light reel + 1K followers) reel + 3-slide carousel built from clean giant-light frames
metadata:
  type: project
---
2026-11-21 thank-you post for IG @cosmicnik3d ("Tropical Nik"). User picked reel + carousel, real 3D scene look.
Outputs: output/ig-thanks-1m5/ (reel.mp4 11 s 1080x1920 60 fps, slide-1..3.jpg 1080x1350, caption.txt, frames/ = clean scene plates t 3–14).
Source: src/hyperframes/videos/ig-thanks-1m5 (index.html overlay with __at(t), slides.html, render.cjs puppeteer capture; not a HyperFrames comp). Re-encode: see ffmpeg mix in session (Frozen Star bed at 20 s + swish-soft + air-swell, volume +5.2 dB limiter, −17.2 LUFS).
Reusable: giant-light build/grab.cjs now has NOCAP=1 (hides captions); `thumb&clean` drops overlays; viewport must stay 1080x1920 (canvas is fixed, smaller VIEW crops). zsh needs ${=TS} to split a t list.
REJECTED by the user: they posted their own dashboard screenshot instead ([[milestone-posts-real-screenshot]]). See [[giant-light-short]], [[cosmic-nik-channel]].
