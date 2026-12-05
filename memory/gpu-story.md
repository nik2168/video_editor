---
name: gpu-story
description: GPU evolution long-form (Code Nik), rebuild of cloud v2 "How Gaming GPUs Built the AI Era" in the M1 3d-story look
metadata:
  type: project
---
2026-12-05: user asked to re-edit the cloud v2 GPU video (~/Downloads/Code Nik, 8:42 1080p, toy blocks, typed source cards,
no clips/memes) in the M1 film's style. Slug `gpu-story`, kit `3d-story-kit`, voice Mark at M1 settings.

User decisions (12-05): GPU evolution as one natural story from NVIDIA's founding (pipeline, shaders, CUDA, parallel,
tensor cores, ray tracing, DLSS, AI boom, keynotes, Arm chips incl. Apple GPU cores); NO on-screen chapters; ~8 min,
may stretch to 12 if engaging; official gameplay (NVIDIA GeForce / publishers, streamer clips only as fallback) replaces
own footage; NVIDIA + Apple keynote clips allowed like M1; every voice line gets a 3D picture that explains it.

Spine: one game frame followed 1999→2025 (raster, shader, ray traced, DLSS pixels, AI frames) with the AI story alongside.
Script v1 at videos/gpu-story/script.txt (~2,170 words, ~11:30); facts in config/sources.md + config/v2/.
User rewrote the opening (DLSS / "AI slop" / Denny's angle); script approved 12-05.
Status 12-05: voice v1 done (iterations/voice-v1.mp3, 12:37 with clips); 60 s look sample at iterations/sample.mp4, awaiting look + voice OK.
Footage lessons: NVIDIA/Rockstar trailers have title cards, fades and burned-in text; pick in-points from 0.25 s contact sheets, never 2 s ones.
GTA V Enhanced (Rockstar) has only ~2.4 s clean (16.2-18.6). Crysis 2007 official is age-gated; using Crysis Remastered trailer.
Fortune page times out in evidence.cjs (networkidle2); NVIDIA timeline is JS-rendered, "RIVA 128" not found. Related: [[3d-story-kit]], [[m1-air-still-good]], [[feedback-m1-v3-look-approved]].

12-05 opening v2 (user: add memes, a Jensen conference clip, latest DLSS, better start): DLSS 4.5 "23 of 24 pixels" (NVIDIA DLSS 5 release),
Jensen GTC 2026 clip-jensen-dlss5 ("Just as GeForce brought AI to the world, AI is now going to go back..."), DLSS 5 demo footage,
memes always-has-been / Fry take my money / Homelander disgust (green-screen YouTube, 1080p). Re-voiced opening + dlss only.
evidence.cjs: nvidianews DLSS 5 page capture missed the phrase (shows page top); redo with a scroll fix before the dlss section.
12-05 user: "33 years ago" had a weird slowness → re-voiced as "three engineers who met in a Denny's booth thirty-three years ago" (no commas);
FINAL = 1080p 30 fps, not 4K (video.json "height": 1080; kit option added: project.py HEIGHT/WIDTH, cut.py, render.cjs scale, studio.js size).
Opening meme 1 swapped: always-has-been key looked broken → is-this-a-butterfly still ("is this a real frame?"). RIVA 128 say-map = "Reeva one twenty-eight".
Remaining 3D modes split: film/modes-a.js (frame/parallel), film/modes-b.js (AI era); scene.html merges MODES + MODES_A + MODES_B.
12-05 FINAL RENDERED: videos/gpu-story/gpu-story.mp4 1920x1080 30 fps, 12:51.6, -14.1 LUFS; gpu-story.en.srt + upload.txt + config/CREDITS.md; NOT uploaded, thumbnail separate.
Lessons: Whisper on the full mix came out unpunctuated lowercase — fix = whisper-cli --prompt with a punctuated sentence (not -mc 0). Trailers burn in text: check 0.5 s sheets
(GTA V Enhanced clean only 15.5–18.3; GTX 1080 launch reveal at 58.6; GTC24 humanoid close-ups from 7.0). evidence.cjs now viewport-screenshots after scroll (old clip bug captured page tops) + --until-dom/--nth.
Weak spots left (one fix round cap): shaderwave ripples look like target rings, numpix too coarse, attention top empty, rack72 narrow.
