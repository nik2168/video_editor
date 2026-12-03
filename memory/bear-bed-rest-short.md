---
name: bear-bed-rest-short
description: 2026-11-17 wood-frog sequel Short "3 months in bed vs hibernating bear", same Rocketbox girl; script v2 (user's text) approved; FINAL rendered 11-17 (1080p60 54.6 s) + kit + thumbnail, not uploaded
metadata:
  type: project
---

Wood-frog ([[wood-frog-short]]) was the best Tropical Nik performer as of 11-17, with 70% retention and +4 subs. The user asked for similar "human can't, animal can" topics and picked bed rest vs bears, with the **same girl (rb08)** so the Shorts read as a series.

Plan: ~/.claude/plans/this-frozen-human-and-shimmying-scott.md. Script v1 is in input/bear-bed-rest/script.txt (n1–n12 in wood-frog's beat shape, with a fact header). Build = fork of src/hyperframes/videos/wood-frog (hospital / muscle cells / den worlds).

**Why:** the format works because of an "if YOU…" hook, a mechanism you can see in cells, and a real animal that gets away with it.

**How to apply:** the other series candidates are naked mole-rat (18 min without O2, fructose), elephant p53, goldfish alcohol, axolotl, tardigrade, Greenland shark and beaked whale. Facts get verified per pick. See [[tropical-nik-shorts-ideas]].

**11-17 progress:** script v2 = the user's own edit, grammar touch only. Project forked to src/hyperframes/videos/bear-bed-rest (wood-frog copy: build scripts repointed, but lab/cells/forest/frog.js are still frog worlds). Mark voice, all 12 takes Whisper-clean (n3 "fibers" and n11 "110" are false mismatches), 54.6 s, beats.js written, preview in output/bear-bed-rest/voice-v1.mp3. Bear = Sketchfab WildMesh "Realistic Animated Bear" (user downloaded, CC-BY), converted to metal-rough in src/assets/models/bear/bear.glb, 81 clips (Lying_Breathing_01 / Trans_Lying_to_Stand / WalkSlow); texture is grizzly brown, darken it in code for a black bear. Look test page: test-bear.html in the project (PAGE=test-bear.html build/grab.cjs). Next: hospital world (girl lying in a bed), muscle-fibre cells, den, then shots.

**11-17 build v1:** new worlds in the project's assets: hospital.js (girl rotated Rx(-90) onto the bed, blanket slab, clock + DAY calendar, standing wobble pose), muscle.js (one world for both: per-block path p 0..2, the human plays it forward, the bear forward then BACK), den.js (snow dome with an arched mouth cut from the index, the WildMesh bear; the lying clip curls ~0.7 m to -X so the root is re-centred; x-ray = dark navy scan look + thigh muscle/bladder/urea dots on bones). Strength bar = DOM #bar driven by sh.bar in main.js (white, no numbers). SFX cues rewritten in build/sfx/make3.py (no 16:9 mix yet). Preview: preview/index.html (rscale 0.5), stills via PAGE=preview/index.html build/grab.cjs; preview/assets symlink is needed.

**11-17 v2 (user: SFX "so harsh", girl's stand-up + bear walk need work; liked the whooshes and bear paw steps):** preview-v2.mp4 at -14.1 LUFS. The harsh sources were tick.wav (73 % of energy >4 kHz), sparkle.mp3 (84 %), the glass-tick/ping/chime 2–5 kHz tones and the door creaks. Those are dropped or low-passed, repeats are cut about 3x (201 → ~115 cues), and the v1 cue script is saved as make3_v1.py. The girl now sits up from the bed edge, leans and pushes up, then her knees buckle and she grabs the rail. This uses leg IK in hospital.js, a lowered MATTRESS (0.52) and a side camera; the bed lean sign is −angle about her right axis = forward. Bear WalkSlow has root motion baked in: one stride = 0.762 m per 2.667 s loop. The root only advances one stride per loop (adding a constant speed doubled the motion, made the feet slide and snapped back at the loop).

**11-17 FINAL:** output/bear-bed-rest/bear-bed-rest.mp4 (1080x1920, 60 fps, 54.6 s, -14.1 LUFS, peak -0.9). The kit is bear-bed-rest.upload.txt (recommended title "Why a bear wakes up strong and you don't"). thumbnail.jpg is the sleeping face from above, a re-framed still via ?cam=0.25,1.35,-0.45,0,0.66,-0.8,28 at t=1.1, because the opening shot itself is under the chin. Not uploaded yet, and there is no 16:9 compilation part yet.

**11-17 thumbnails (user: "keep the background" and 2 more from the best shots):** thumbnail.jpg = sleeping girl with the monitor and ward behind (?cam=-0.95,1.35,-0.05,0.25,0.95,-0.92,50 at t=1.1), thumbnail-2-den.jpg = bear asleep in the snow den with pines (t=31), thumbnail-3-spring.jpg = bear walking out in spring (t=53.6). The den mouth is now cut per pixel in the mound shader (smooth arch). This was done AFTER the final render, so the rendered MP4 still has the stair-step mouth edge until it is re-rendered.

**11-17 FINAL thumbnail = the user's pick:** the 0:21 frame (girl sitting on the bed edge with the clock, DAY 90 calendar and monitor). It's re-rendered clean at data-rscale=2 (supersampled). Captions and #bar are removed via EVAL, the hospital update is wrapped to dim the env and point lights, plus a narrow warm key + cool rim SpotLight, then ffmpeg eq/unsharp/vignette. Wide spotlights blew out the white bed (bloom), so keep them narrow. The old pick is thumbnail-alt-sleeping.jpg.
