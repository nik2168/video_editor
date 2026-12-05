---
name: charkhi-dadri-short
description: 2026-11-24 Tropical Nik 16:9 3-4 min (was 9:16 Short, user changed) on the 1996 Charkhi Dadri mid-air collision; script v3 in script.md awaiting OK
metadata:
  type: project
---
User grew up near there (told the story as a child; not born then), wants NO personal line. English, Mark voice, opens on a boy on a roof at night who sees the glow, then the true story; realistic. Boy = narrative device, unnamed. Files videos/charkhi-dadri/{script.txt,script.voice.txt,config/facts.md}; plan ~/.claude/plans/next-3d-short-i-adaptive-firefly-of-a0a17731-*.md. Primary source = Lahoti report PDF on SKYbrary (32383.pdf, text layer extractable with PDFKit).

Corrections made: "deadliest MID-AIR collision" (not largest crash; Tenerife 583), Delhi→Dhahran (not Dubai), closing line generic (user: don't mention India). Never say: survivors found, shared corridor cause, turbulence cause, pilot steered away.

**Why:** proven demand (22M Short, 21.6M Dhruv Rathee), so ours needs the cockpit/last-seconds + roof angle.
**How to apply:** gates = script edit → voice → stills → 15 fps preview → final; fork [[jupiter-moons-short]]; Sketchfab planes (CC-BY listed, verify) need the user's login. See [[voice-single-take]], [[real-proof-for-explanations]], [[ai-voice-disclosure]].

**11-24 change:** 16:9, 3-4 min, deeper, animated satellite maps with exact plane positions + paths, TCAS explained at the end. Models found without login: Objaverse glbs in videos/charkhi-dadri/assets/models-src (747-100 shape b104c.glb, il76.glb, CC-BY); FGMEMBERS/IL-76 (GPL-2) has a cockpit. Report has 46 NM / 74 NM / LUNKA 177 mi positions, closure 1,300 ft/s.

**11-24 preview v1:** voice Mark seed 11 one take, atempo 0.82 = 228.7 s, all words OK. Project src/hyperframes/videos/charkhi-dadri (new lean code: util/planes/people/village/mapw/main/ui.js; ui.js = one 2D canvas overlay). videos/charkhi-dadri/iterations/preview-v1-15fps.mp4 AWAITING WATCH. Gotchas: pow(negative) after a saturation mix = NaN that bloom spreads as green/yellow rectangles; grade uniforms must be set BEFORE fx.frame. Open: villagers/boy look western, no SFX yet, Il-76 T-tail not cut, Il-76 leaves frame at 1:54-1:57.

**11-24 v2 direction (user: v1 = "10%"):** GENERIC story, no country/town/airline/location/maps of real places; modern town; Zack D level graphics; realistic cockpits; camera moves. Look-dev moved to BLENDER EEVEE (src/blender/charkhi-dadri/{lk,ck,roof,air}.py; assets videos/charkhi-dadri/assets/blender-src; Rocketbox Pilot_Male_01/02 uniforms). 8 hero frames in iterations/lookdev-v2, script iterations/script.v4-generic.voice.txt (583 w) AWAITING OK. Render cost at 720p: cockpit 3 s, air 3-8 s, roof 13-45 s/frame. User rule: white-only, 1-2 word captions, no HUD.

**11-24 render choice:** user wants THREE.JS at time-freeze quality (Blender too slow). Pipeline: model/pose in Blender -> freeze + export glb (webp) -> look.html/look.js in the project with fx.js; ~0.2 s per 1080p frame at 8 sub-frames (Blender 3-45 s). Frames in iterations/lookdev-v3-threejs AWAITING OK. Town windows/glow, hands on yokes, skinned rigs (not frozen) still to do.

**11-24 preview v2 (generic, all Three.js):** videos/charkhi-dadri/iterations/preview-v2-15fps.mp4, 2:59, 6 min render (15 fps, sub 3), AWAITING WATCH. Code: assets/{main,cast,town,rooms,ui}.js (v1 kept in assets/v1). cast.js = Rocketbox rigs w/ face shapes + CCD arm reach. Timing: whisper -dtw + silence snap (scratch snap.py) -> words.json + sent.json (plain -ojf rounded to whole seconds). Open: boy background, fireballs faint, hands not exactly on yokes, plane wide shots repeat, cloud shots flat, no SFX, TCAS uses the same two planes.

**11-24 v3 (user: v2 = 60%):** plan approved (plan file rewritten): own voice (voice-v5-nikhil.wav, seed 7, 115.8 s), script v5 in script.voice.txt (names Haryana/India/date; hook = deadliest MID-AIR collision), one house + lawn + pond + pines (meadow.js), cloud2.js (Perlin-Worley), fallen.js (broken burning planes), ref = Skydiver Short in ~/Downloads (subject passes the lens into the next subject). Stills in iterations/lookdev-v4 AWAITING OK; map / height bar / hands stills + shots + SFX still to build.

**11-24 look v5:** user asked for fog + darker: height fog (meadow.js onBeforeCompile), misty() puffs over pond/trees, SKY eve4, dark cloud lighting; stills in iterations/lookdev-v5-fog AWAITING OK.

**11-24 look v6:** lawn re-matched, real window panes + porch/garage lamps + analytic light scattering in fog (uLp/uLi in height fog), street sign removed; iterations/lookdev-v6-lights AWAITING OK.

**11-24 look v7:** scanned-fir impostor forest (fir.webp 8 angles, blended cards, 620 trees), patchy noise height fog, real HDRI dusk sky dimmed + horizon haze sphere; iterations/lookdev-v7-forest AWAITING OK (fir b render came out blank, unused).

**11-24 HANDED to Fable peer** (user explains next changes to it): videos/charkhi-dadri/HANDOVER.md; user on look v7: "mostly perfect".

**11-24 evening (this session took over):** v3 film assembled in assets/main.js (116.6 s, own voice v5, SFX mix via build/sfx/make-cd.py); 20 frames + 15 fps sound preview in videos/charkhi-dadri/iterations/final-look-v1 and preview-v3b-15fps-sound.mp4 AWAITING OK before the 60 fps final (about 35 min). Details in HANDOVER.md.
**11-24 late:** user on v3b: "mostly good" but sounds missing (events were 20 dB under voice), voice too fast/essay, halo blur. → preview-v4-15fps.mp4 (153.9 s, v6 scene voice tempo 0.90 + pauses, loud event bus) and 9:16 generic short-v1-15fps.mp4 (92 s) AWAITING WATCH; details in HANDOVER.md.
**11-24 v5:** user asked Mark voice (both), background sfx slightly lower, slight red explosion glow on house; preview-v5 (160 s) + short-v2 (90 s) AWAITING WATCH; upload.txt needs the AI disclosure paragraph ([[ai-voice-disclosure]]).
**11-24 kit:** FINAL 2:40 1080p60 + upload.txt + thumbnail (A boy + two burning planes, "349 LIVES"; b/c in thumbnails/) done, not uploaded; publish Fri 11-27 7:30 PM IST proposed; synthetic-flag choice left to user (Mark voice + real event). Research: nobody else shows the ground witness; 9:16 Short still has no kit.
**11-24 Short v3 FINAL:** short/charkhi-dadri-short.mp4 (95.3 s, 1080x1920 60 fps, new one-take Mark seed 11 with "12 November 1996, in Haryana, India" line; build/render-short.sh); Short has no kit/thumbnail yet. User-supplied AI plane image + "DELHI 1996" behind planes = thumbnails/d-delhi-1996.jpg, main-thumbnail choice pending.
