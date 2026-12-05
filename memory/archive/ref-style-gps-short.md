---
name: ref-style-gps-short
description: 2026-10-26 Opus run of the ref_video/ (Video-24409/92309) periwinkle essay style — 19 s GPS/brain Short, Russell phonon voice, build.py pipeline
metadata:
  type: project
---
2026-10-26: user asked Opus to beat a peer Sonnet session (output/phonon-demo, 7 s) at recreating ref_video/Video-24409.mp4 + Video-92309.mp4 "exactly". Result: output/ref-style-gps/demo.mp4 (19 s, 9:16, −14 LUFS), v2 same day: VO = pro_voice.py --no-denoise --amount 0.8 on the raw TTS (user heard glitches from voice-clean.sh: DeepFilterNet adds clicks to clean TTS — never denoise phonon output), music data-volume 0.4, sfx 0.6, scene cuts derived from transcript; 1080×1920 thumbnail in the same periwinkle look (thumb/ → thumbnail.png). Upload kit ready 2026-10-26 (ref-style-gps.mp4 + ref-style-gps.upload.txt, thumbnail-1-ai-shrinking lead with Claude/ChatGPT/Gemini cards, kept above Shorts overlay zone); not uploaded yet.

Ref style: periwinkle radial bg, grayscale photo cutouts mid-frame, pixel-grid dissolve between subjects, condensed caps (~105 px @1080) typed per char at x≈190 y≈330 / bottom y≈1320, tiny italic connector words, white orbit ellipse + floor glow ring, small UI props; bass-heavy bed ≈ voice level, ~4 SFX/s.

**How to apply:** reuse output/ref-style-gps/build.py (transcript.json → index.html from template.tpl + pre-mixed sfx.wav). Phonon TTS = POST localhost:11434/v1/audio/speech {model:"phonon:40m-en",voice:"Russell"}. hyperframes remove-background only handles people/organic shapes (cars fail) → GrabCut via `uv run --with opencv-python-headless`. match-music.py stalls on multi-hour incompetech tracks: pass explicit titles. glitch-2.mp3 (from the peer's SFX set) is 3.5 s of loud continuous static, not a blip: always trim it (cue dur=0.15 + fade) or it builds a "radio noise" bed (user caught it). Galactic Rap @52 s matched this ref bed best.

Related: [[reference-style-recreation]], [[voice-tts-tooling]]
