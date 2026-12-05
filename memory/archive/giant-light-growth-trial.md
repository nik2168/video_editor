---
name: giant-light-growth-trial
description: "2026-11-24 IG trial-reel re-cut of the growth Short: edited from the final MP4 (3D project deleted), hook '100 metres every minute', new Mark take; preview awaiting watch"
metadata:
  type: project
---

The giant-light 3D project, voice parts and SFX stems were gone by 11-24 (only backup/giant-light-growth/*.mp4 left), so [[giant-light-short]] growth was re-cut from the MP4. User: "what if you grew X metres every minute" hook (X=100), Mark clone new take, no 3D rebuild.
Project src/hyperframes/videos/giant-light-growth-trial: build/voice.py (one try per line), cut.py (plan | preview | final: retimes the burned-caption picture to the new words, inpaints old captions only in hook + end of line 13, elapsed-time counter from Vision OCR of the height readout), sfx.py (DeepFilter residual still held the old voice, so SFX rebuilt from library). Output videos/giant-light-growth-trial/.
v2 (user): no space station at all (hook, lines, HUD label), opens on the NY street with "What if you grew a hundred metres every minute?", ends at "And you're still growing" above the Earth. FINAL 61.1 s 60 fps + thumbnail (Statue of Unity close-up, clean frame 39.0 s of the old MP4) + upload.txt done 11-24, user approved v2; not uploaded. Burned caption times: read from frames (OCR), Whisper is 0.2-0.3 s off.
**How to apply:** keep stems + caption-free masters of reels; a re-voice without them needs this workaround.
