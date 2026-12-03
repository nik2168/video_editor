---
name: youtube-uploader
description: API uploader RESTORED 2026-11-29 (YouTube 3 channels + 2 Instagram accounts, FB via IG auto-share)
metadata:
  type: project
---

2026-11-16 the API uploader was deleted (user's choice, uploads went manual). 2026-11-29 the user asked for it back: restored from git 6f560cf into src/tools/youtube-upload + playground Uploads tab, adapted to videos/<slug>/ kits.
YouTube: Tropical Nik, Cosmic Nik, Code Nik on one Google login (Otis YT handled by the user). Instagram: Tropical Nik + Otis under one Meta account; each auto-shares to its FB page, so FB API posting is off by default.

**Why:** user wants one tool for all uploads; keys already in .env.
**How to apply:** channel map in [[channel-content-map]]. YouTube API uploads from an unaudited project lock to private → "Apply to video" route; IG can't be scheduled on Meta's side (tool posts at the time, Mac awake).
