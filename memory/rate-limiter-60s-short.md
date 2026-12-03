---
name: rate-limiter-60s-short
description: 2026-11-04 57.4 s system design Short in flat geothermal look, Kokoro am_puck 1.06, new cutaway `sys` shot type; rendered, awaiting listen, not uploaded
metadata:
  type: project
---
2026-11-04: user's own script, refined, for "design a rate limiter in under 60 seconds". Output `output/rate-limiter-60s/` (mp4, en.srt, upload kit, thumbnail = frame 0). Project `src/hyperframes/videos/rate-limiter-60s`; shot list is `build/mkshots.py`. No music, real library SFX (own short `build/sfx.py`). Long-form link GpJKmgBKgkw (found in src/tools/youtube-upload/series/system-design.json).

**Reusable:** kits/cutaway `sys` type = one architecture world the camera travels through, works in portrait (nodes, edges, packets, bucket, countdown clock, veil, clips). Good template for the next "X in 60 seconds" Short. [[google-geothermal-long]], [[kokoro-onnx-voices]]

**Gotchas:**
- Kokoro: raw "Redis" = "ridiz", use "Reddiss"; "AWS" phonemizes by context ("oz" in a short fragment, right in a full sentence): test the real sentence; "A.W.S." is slow with a pause, user rejected it; raw API/APIs are right; "SDKs" drops the s, use "S D Ks". Check with Tokenizer().phonemize.
- Never name a class `mark` inside a story stage: story.js does stage.querySelector(".mark") for insertBefore, and blank frames result.
- `hyperframes check` report JSON holds runtime errors; template-literal querySelector fails lint and skips the browser run.
- `at`-type cue keys only resolve under deep() keys (at, out, until...): windows must be [{at, out}], not bare arrays.

**v2 (2026-11-04, user asked for the long rate limiter video's visuals, no memes):** `src/hyperframes/videos/rate-limiter-60s-v2`, `output/rate-limiter-60s-v2/`, 57.4 s, same voice. Built on the long video's kit copied from backup/rate-limiter-explained/video/build (kit.js/css patched to 1080×1920; dot-matrix titles, dark cards, dotted lines, white-ball bucket, live token count). Portrait sizes live in build/src/s1.html; all motion is a pure function of t via RL.scene. Redis/AWS marks white to keep the one-blue palette. This is now the template for "system design in 60 s" Shorts; v1 flat cut kept for comparison. Awaiting listen, not uploaded.

Kits cutaway + rushborn (mk-landscape.sh) deleted 2026-11-25 at the user's request; recover: git checkout HEAD -- src/hyperframes/kits/<name>.
