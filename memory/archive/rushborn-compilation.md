---
name: rushborn-compilation
description: 2026-11-12 compilation #1 (stopwatch bridges, done + kit); #2 from 11-14 uses in-world camera transitions, see weekly-compilation-plan
metadata:
  type: project
---

User idea (11-12): Rushborn Shorts do well → same Shorts merged into a 4–5 min 16:9 long video each week, little extra effort. User chose: native 16:9 re-render (not pillarbox), object-handoff + "NEXT: title" bridges with one common element (I chose a low-poly brass stopwatch), polyfork.dev for models.
Order #1: rushborn-intro → armor-bullets (rebuilt low-poly v4, user asked "don't have good models") → feather-melon-v2 → gun-fire-sky v3 → spring-asteroid v2 → cat-horror (already 16:9).
Pieces: `src/hyperframes/kits/rushborn/mk-landscape.sh <project>` derives `<project>/landscape/` (scene.js `LAND` from `<html data-ar="16x9">`, same vertical FOV so the 9:16 frame is the centre strip; overlays zoomed .5625 into it, captions 112px). Bridge = `videos/rushborn-compilation-1/bridge` (dial face shows prev last frame in screen mapping → watch → crossfade → next first frame; ends SSIM 0.99999). `build/compile.sh` renders bridges + concats with loudnorm −14; `build/bridge-sfx.wav` whoosh+ticks. Parts go to output/rushborn-compilation-1/parts/ (picture render + audio stream-copied from the Short's final mp4).
**How to apply:** new Rushborn Shorts should be built 16:9-ready (LAND switch) so each week is mk-landscape → render → compile.sh. See [[rushborn-3d-short-look]], [[cat-horror-short]], [[armor-bullets-short]].

Status 11-12 night: #1 ASSEMBLED `output/rushborn-compilation-1/rushborn-compilation-1.mp4` 4:12.7, −14.0 LUFS, peak −1.3 dBFS; seams SSIM ≥0.98. armor-bullets v4 (low-poly polyfork, `videos/armor-bullets-v4`, 16:9 only, no portrait table yet) known weak: ghost shot = purple disc on tunic (no skin mesh), dent ring shows through, mace reads as dark stick. Chapter starts: 0:00 armor, 0:45 feather, 1:40 gun, 2:27 spring, 3:22 cat. Awaiting user watch; then chapters/title/thumb/kit (not done). zsh gotcha: unquoted $VAR lists don't split — run loops via bash -c.
11-12 user: "rest is okay" → intro removed (never use, see [[rushborn-intro]]); final 4:05.2, −14.1 LUFS, opens on armor. Chapters now 0:00 armor · 0:37 feather · 1:33 gun · 2:20 spring · 3:15 cat. Next: packaging.
11-13: upload kit done → `output/rushborn-compilation-1/rushborn-compilation-1.upload.txt` (CHANNEL = Tropical Nik, chapters, merged credits) + thumbnail-1-five-stories.jpg / thumbnail-2-spring-asteroid.jpg (source `src/hyperframes/thumbnails/rushborn-compilation-1/t.html`; captions burned in at y≈770, crop cells above it). puppeteer npx cache + ~/.cache/hyperframes chrome are gone → screenshot with system Chrome `--headless=new --screenshot`. User said leave the repo's "rushborn" names as they are (only kits say Tropical Nik).

Kits cutaway + rushborn (mk-landscape.sh) deleted 2026-11-25 at the user's request; recover: git checkout HEAD -- src/hyperframes/kits/<name>.
