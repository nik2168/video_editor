---
name: space-stills
description: 2026-11-26 IG 4:5 space stills + FB 360 panos lane (own renders only); v2 refined (real NASA Moon data, oblate planets, fact slides) in videos/space-stills, awaiting user look
metadata:
  type: project
---
New lane alongside reels: IG @cosmicnik3d photo/carousel posts with in-app music + FB 360 photos, 3/week Mon/Wed/Fri 7:30 PM IST, one FB 360 per week. User chose OWN RENDERS only (reposted NASA photos risk the Meta "unoriginal" rule while the account is flagged "establish presence").

Renderer: videos/space-stills/assets/stills.py (`still <scene> out.png` 1080x1350, `pano <scene> out.jpg` 6000x3000 + GPano XMP written in pure Python, no exiftool) + scenes.py. Sky = ESO eso0932a equirect; black holes go through videos/black-hole-logo/assets/render.py (trace now returns escaped dirs; FAR/ESC globals cap far steps, logo path unchanged).
Batch 1 in posts/: black hole (+360), earthrise (+360 at 60 km), falling-in 5-slide carousel, Jupiter + Io shadow, North India at night from 1,500 km, Saturn; each has upload.txt (caption, tags, music mood, CC BY credit). contact-sheet.png at top.
Lessons: 8K night map is too coarse below ~1,500 km; telephoto Moon ground needs ss=4 and no bump; Io itself has no texture so keep it out of frame.
Related: [[cosmic-nik-brand-v2]], [[cosmic-nik-channel]], [[publish-timing]].

v2 (same day, user asked "more realistic + actual facts"): every post is now a carousel = render + facts.png (assets/slides.py, headless Chrome, Kanit 900 + DM Sans, orange #FF7A1A, sources on slide); falling-in slides carry Sgr A* distance labels. Moon = NASA CGI Moon Kit (16K LROC colour crops via assets/prep_moon.py + 16 ppd LOLA relief); ldem_64 (1 GB) download kept stalling, skipped. Jupiter/Saturn 4K maps, oblate (flat=), limb darkening, ring shadows + unlit-ring dimming. Moon 360 = 100 km over Copernicus with Earth at its true ~68 deg elevation. Telephoto Earthrise ground can't be sharp from any global map: keep horizon in the bottom ~12%.
