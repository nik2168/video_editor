---
name: otis-skill
description: "2026-11-21 /otis-kit-skill skill + src/hyperframes/kits/otis-kit built from a study of 3 @itsreziee videos (video_ref/reziee); showreel rendered, awaiting user watch; pivot line + sign-off not yet chosen"
metadata:
  node_type: memory
  type: project
  originSessionId: a8b7d7ff-b1d3-475b-939e-841d0d6ff550
  modified: 2026-11-21T15:35:15.997Z
---

2026-11-21: user downloaded @itsreziee's 3 videos (`video_ref/reziee/`) and asked for a generic Otis skill + kit that learns her patterns (thumbnails, edit, memes, script) without copying. Replaces paper-mode for [[otis-channel]] videos; paper-mode stays for Code Nik.

**Built:** `.claude/skills/otis-kit-skill/` (SKILL, script, edit, memes, packaging, refs/ with study README, 23 sheets, transcripts, thumbs) and `src/hyperframes/kits/otis-kit/` (new.py, assemble.py, otis.css/js, thumb.py). One root composition, no sub-comps (check warns `nested_structure_needs_subcomposition`, expected). Showreel = kit test: `new.py otis-showreel --demo` → `videos/otis-showreel/otis-showreel.mp4` (42.5 s, 60 fps, no voice) + 3 sample thumbs. Look board + her ref frames + 12 caption clips in `others/otis-look/`.

**User decisions (11-21):** new look from her patterns (not paper cream cards); clone voice 3–5 min; recordings must show as a LARGE window floating on a wallpaper stage (rejected my first small window-in-card frame); captions = her simple large lowercase text on black with the smooth word-rise.

**Study numbers:** 10 hard cuts/min, 4 s median shot, 190–230 wpm, voice never stops, 4–9 jokes (memes small + centred on black, front-loaded), best video = broad "Top 1% use macOS" with a no-text thumbnail.

**Gotchas:** `object-view-box` does not crop video in HyperFrames renders → kit scales the whole take and uses `clip-path` + a separate shadow div. Render 60 fps with `-f 60`. thumb.py finds puppeteer-core in `~/.npm/_npx/*/node_modules` (NODE_PATH).

**Refine pass (11-21, user: showreel good, but "match her style exactly as possible"):** caption words now rise with overshoot + scale (back.out 1.9, 0.5 s), ONE size (176 px, system bold sans), max 16 chars per card (auto-split); icon orbit = burst from behind hero → drift → fast whirl with blur → collapse; added `wall`, `loop`, shot-level `"phrase|+0.6"`. Narrated showreel `videos/otis-patterns/otis-patterns.mp4` (48.9 s, 60 fps, own clone voice, −14 LUFS after −2.4 dB; raw render came out −11.6). `# GAP` in voice.py gave only 0.77 s, not 1.6 s. align.py now also reads build/otis.json.

**First real video (11-21):** `m1-air-2027` ("Is the M1 MacBook Air Still Worth It in 2027?", 5–6 min, user's own 4K B-roll + screen recs). Sign-off chosen: **"Okay, bye."**; pivot line still open. Camera B-roll = mix (full frame for hero/gameplay, floating for details). Work split with Sonnet + Haiku peer sessions (footage log, facts) while Opus owns kit + script.

**Open:** user has not yet watched the narrated showreel or the refined motion; recurring pivot line + sign-off to pick at the first script gate (script.md §4); zoom rule kept as "only when unreadable" (her videos zoom more) and opening-only music bed, both my defaults, not confirmed; only shot type not built: device (MacBook) mock-up.

**v2 (11-23, user: match the reference even more precisely):** 60 fps measurement in `refs/MOTION.md` (law: camera moves 0.3–0.45 s then dead still; stage + window move together; whole-frame dim and blur; keys turn white on their spoken word) and `refs/BEATS.md` (phrase-by-phrase picture choice). New `kits/otis-kit/beats.py` + `beats.md` = phrase map, one picture per spoken phrase, approved WITH the script before recording; `capture.md`; quality bar printed by assemble.py; `otis.json "v": 2` gates it so m1-air-2027 builds unchanged. Test: `videos/otis-ref-match/` (38.9 s 60 fps + ref-vs-ours.jpg), awaiting user watch. Voice of the ref channel: real vs AI undecided from waveform (lean 60/40 AI or heavy AI clean-up).

**v2.1 (11-23):** spring captions, expanded glow word (SFNS.ttf copied locally, git-ignored), icon chain = fitted 3D dolly, blue wallpapers (src/assets/branding/otis/wallpaper-blue*.svg, PNGs in videos/otis-ref-match/assets/wallpaper), feathered boxes, directional pan blur; awaiting user watch.

Related: [[otis-5-mac-apps]], [[paper-mode-skill]], [[videos-folder-layout]], [[story-asset-rules]]
