---
name: otis-finder-tips
description: 2026-11-27 Otis Finder tips — on-camera A-roll + full-screen takes; v2 look approved (bottom-right webcam, 3D-Short captions, smooth zooms, +7.7% pace); FULL 6:51 render
metadata:
  type: project
---
Otis video #10 "Finder settings" (slug finder-tips). User recorded the whole script ON CAMERA themselves (~/Movies/VN/1795764649476264.mp4, 7:21, 3:2 pillarboxed, −37.8 LUFS) + 12 screen takes in ~/Desktop/recordings (2880x1800 60 fps). Toolbar section was NOT spoken (take unused).

- Voice: ffmpeg chain in videos/finder-tips/build/voice-chain.txt (+22 dB, afftdn, deesser, EQ, comp) + two-pass loudnorm −14 LUFS → assets/voice/vo.wav.
- Grade: build/grade.txt (curves mid-lift keeping blacks; the first gamma version looked milky) baked into assets/aroll/graded.mp4.
- User choices: intro full-screen on camera → camera GLIDES into a tall right card (~30%), recordings float left; full-screen returns on handoff lines; captions = BOTH small full subtitles (config/subs.txt, hand-corrected Whisper) + Otis key-phrase captions; soft intro bed only (Digital Lemonade, Kevin MacLeod CC BY — credit in description); "super smooth" moves + subtle whoosh SFX (build/sfx.py).
- Kit additions (otis.json, additive): "aroll" {src, side, area, pos, glide}, shot "ar": full|side|hide, shot type "ar", cap "bg": "aroll", "smooth", "camd", "subs".
- Gate: 84 s sample videos/finder-tips/iterations/sample-60s-v1.mp4; then remove "end" from otis.json for the full film.

Related: [[otis-skill]], [[otis-channel]], [[otis-ref-exact-style]]

**v2 (user notes 11-27, approved "its good"):** no music at all; intro rumble (20-300 Hz) cleaned separately (build/denoise.py: noisereduce print from quietest frames + own intro print + 105 Hz HPF, intro re-levelled); webcam = bottom-right landscape card [1384,744,496,292]; bottom captions = 3D-Shorts look (Inter 900, 10 px dark stroke, hard shadow), 2-3 words, ALWAYS centred, logos inline (otis.json "subicons": Apple/Finder/Windows/Settings, once per 20 s); recordings FULL SCREEN ("full": true) with zoom in only when explained, back out after ~4.5 s; voice paced up slightly with lips kept in sync (build/speed.py: per VN clip, factor 1.01-1.10 toward 172 wpm, frame-exact, 441.5 s -> 409.8 s).
**How to apply:** reuse this setup (aroll card + subs + speed.py + denoise.py) for future on-camera Otis videos.
**Packaging (11-27):** thumbnail = t2-face (own face cutout from the A-roll via src/tools/cutout.swift + real Finder icon + "hidden / by default"), title "20 Mac Finder Tricks I Use Every Day" (title.py 100/100); kit in videos/finder-tips/upload.txt. Research: face+Mac (Geeky Vikas 23x subs) and giant Finder icon (by Roman 10x) were the outliers.
**FINAL (11-27):** videos/finder-tips/finder-tips.mp4 rendered 6:50.6 1080p60, −13.8 LUFS (render −1.5 dB post), 29 min render; not uploaded.
**FINAL v2 (11-27):** layout changed to blurred dark wallpaper (stagedim .78, stageblur 48) + whole-screen 16:10 card top-left [16,16,1677,1048] + facecam over its corner [1460,796,444,268], captions top 946, zoom scales the whole card (user OK), SFX −4 dB. videos/finder-tips/finder-tips.mp4 6:51 1080p60 −13.6 LUFS. Full-screen v1 kept in iterations/.

**11-27 face swap (FINAL now):** user re-exported from VN with own grade + enhanced voice (~/Movies/VN/1795785911219538.mp4, same cut, audio +30 ms vs old). Used AS IS (no grade/denoise): `NEWSRC=<mp4> speed.py` replays build/speedmap-ref.json exactly → graded-fast.mp4 (1920 wide, no crop) + vo.wav = new-fast.wav untouched. Render came out −19.5 LUFS → post `volume=5.5dB,alimiter=limit=0.85` = −14.3 LUFS. Old-face final kept at iterations/finder-tips-v2-oldface.mp4.
**11-27 thumbnail v2 (current):** t4-fix-this (paper bg, huge Finder icon left, "FIX THIS" Antonio with red THIS + red arrow, new photo cutout right; src/hyperframes/thumbnails/finder-tips/t4-fix-this.html, face2.png = 2x lanczos+unsharp then cutout, alpha eroded 9px to kill pink fringe). Old t2-face kept as thumbnails/thumbnail-v1-t2-face.png.
**11-27 thumbnail v3 (current):** t6-studio-fixit = user studio photo bg + white Montserrat 800 "fix it" (ref: Rogi-style "the best") behind a 400 px Finder icon + liquid-glass dock (icons via NSWorkspace swift export, Safari from /System/Cryptexes). t4/t5 kept in thumbnails/.
