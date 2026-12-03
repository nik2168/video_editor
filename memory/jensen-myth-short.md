---
name: jensen-myth-short
description: 2026-10-30 29.4 s "myth → THAT'S ACTUALLY WRONG → real number" Short on Jensen Huang (ref input/shorts_ref/AQOp….mp4); real photos + cutouts, no After Effects; rendered, not reviewed by user
metadata:
  type: project
---
2026-10-30: the user asked whether a ref Short needed After Effects. It didn't: it was built in HyperFrames.
- Ref: 8.7 s; caricature on a stage → gold frame + ribbon → money ring → swinging wood sign → tombstone → phone bank-balance count-up.
- User chose **real photos + cutouts** over AI-generated art.
- Output: output/jensen-myth/jensen-myth.mp4 (29.4 s, 1080×1920, −14 LUFS, no music, SFX only). Not uploaded, and the user hasn't watched it yet.

**Pipeline:**
- src/hyperframes/videos/jensen-myth/build/build.py reads build/transcript.json and fills build/template.html, writing index.html + assets/sfx.wav.
- Words pop on their spoken word. Montserrat 900 with stacked text-shadow gives the 3D extruded caps.
- Voice: personal_bold_voice via a copied build/voice.py (ai-bubble-pop settings), then pro_voice --no-denoise --amount 0.8, then medium.en transcribe.
- Images: Commons API.
- Cutouts: `hyperframes remove-background` (people only). Objects (GPU) use GrabCut + fill the largest contour.

**Facts used:**
- Nvidia FY26: data center $193.7B vs gaming $16.0B.
- Q2 FY27: data center $89.0B of $96.2B, about 92%.
- Jensen's net worth: about $190B (Forbes $199B on Oct 8).

**Known weak spot:** s3 (bars) holds about 10 s in one look. A v2 should cut it every 2–3 s like the ref.

Related: [[reference-style-recreation]], [[shorts-hooks-no-music]], [[voice-tts-tooling]]

**v2 (2026-10-30, same day; v1 untouched):** the user rated v1 at "40–50% of the original" and asked for about 95%: intense sound that drops down and then boosts up, precise animation, head animation, and 3D camera zooms in and out.
- Project: src/hyperframes/videos/jensen-myth-v2/build/. Output: output/jensen-myth-v2/.
- Pipeline:
  - align.py fuses the medium.en, small.en and Parakeet word times, then applies hand-checked overrides into words.json.
  - prep_assets.py builds the bobblehead rig: body, head and collar PNGs plus rig.json. The neck tucks behind the collar.
  - build.py writes index.html and events.json.
  - audio.py synthesizes a 137 BPM trap bed, the foley and the mix, then masters to −14 LUFS / −1.5 dBTP with ffmpeg alimiter (level=disabled).
- Gotchas:
  - Word times from medium.en were up to 0.6 s off in places. Parakeet (`hyperframes models install parakeet`) is best in the middle of the script. Verify key hits by sibilant onsets in the voice.
  - The pedalboard Limiter adds makeup gain (−9.7 LUFS, +1 dBTP). Don't use it as the master limiter.
  - Openverse timed out, and BigSoundBank sits behind a Cloudflare challenge. Wikimedia Commons audio works (filetype:audio).
  - Use one writer per transform: closed-form spring/pendulum drivers for the bobblehead and the sign, GSAP for everything else.
  - Python 3.11 rejects backslashes inside f-string expressions.

**Upload kit (2026-10-30):** `output/jensen-myth-v2/` contains:
- `jensen-myth-v2.upload.txt`: 3 titles, a description with sources and credits, 15 tags, a pinned comment, and notes.
- `thumbnail-1-actually-wrong.png`: the frame at 5.15 s, the sign over the gilded portrait in the money tunnel.

It's listed first in the playground's Uploads tab. Not uploaded yet. Upload v2 only; v1 is the weaker cut.

**Thumbnail v2 (2026-10-30):** user asked for "clean, character photo, net-worth title, clickbait words". Made `output/jensen-myth-v2/thumbnail-2-net-worth.png` (1080×1920): Jensen cutout (jensen-2.png) on an Nvidia-green glow, NVIDIA logo + "JENSEN HUANG'S NET WORTH / $190 BILLION" in gold Montserrat 900, plus a red tilted "NOT FROM GAMING?!" tag. Source: src/hyperframes/thumbnails/jensen-myth-v2/thumb.html (`W=1080 H=1920 node shot.cjs <out> thumb.html`). Marked recommended in upload.txt. User hasn't reviewed it yet.
Iterations 3 (AI-vs-gaming chips) + 4 (GAMERS DIDN'T MAKE HIM close-up) added same day; user to pick.
User liked #3 text + #4 design → thumbnail-5-combo.png (thumb-5.html), now RECOMMENDED.
