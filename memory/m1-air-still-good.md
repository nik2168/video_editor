---
name: m1-air-still-good
description: Code Nik M1 Air documentary v3 (2026-12-04) — ref-B studio look, Apple-only third-party footage, ~8 min Mark read
metadata:
  type: project
---
v2 (Codex, 5:54, navy SVG diagrams) archived in videos/m1-air-still-good/iterations/v2/; user rated it ~10% of what they wanted.
v3 rebuild decisions (user 2026-12-04):
- Look = ref B (ocv5cNUzZt4): realistic 3D hardware on black-spotlit / light studio sets, tilted real pages with yellow highlight, red marker notes, typewriter datelines. Navy diagrams retired.
- Third-party footage: Apple official event clips only (Jobs, Cook, Federighi), with audio. NO YouTuber clips (MKBHD/LTT/Dave2D).
- HD meme cutouts only (Codex's were blurry); ~8 min natural Mark read (mark-el-6s, 0.6B, one take), earned with new chapters (Intel-era heat, Jobs envelope/2005 switch, M5-vs-M1 Apple comparison).
- Thumbnail stays exactly as is (md5 6cb6171762b1312fba02d6e4ec42b55a).
Pipeline v3: build/voice.py → timing.py (shots.py = (anchor, spec) list; clip holes auto-placed; uniqueness check) → cut.py (film/ Three.js+cards at native 4K via render.cjs, ffmpeg footage/memes, --until N for samples) → mix.py → review.py contact sheet. `# CLIP name` lines make voice holes. assets/delivery symlink = videos/<slug>/assets.
12-04: voice v3 done (whisper-clean, ~8:19 cut); 66 s look sample iterations/look-sample-v3.mp4 sent for approval; HD memes in assets/memes (no HD 'this is fine' / Harold → skipped).
12-04 late: look sample APPROVED ("exactly what I expected"); 10 Three.js modes in film/modes2.js + 12 card kinds in film/cards.js; full 4K cut via `cut.py --name full` (log renders/full-v3.log, `--redo piece,piece` re-cuts single pieces); CLIP_META in shots.py adds datelines to Apple quote clips; credits in videos/<slug>/config/CREDITS.md.
12-04 23:50 FINAL rendered: videos/m1-air-still-good/m1-air-still-good.mp4 (4K30, 8:19, −14.1 LUFS) + en.srt (Whisper medium, diffed vs script) + upload.txt + config/CREDITS.md; not uploaded, awaiting user watch. Lesson: ui.js ink marks use a 1920x1080 viewBox, not 4K; screen recordings that scroll can't take fixed circles.
**Why:** user wants every visual to show exactly what the voice says, no repeats.
**How to apply:** follow plan in ~/.claude/plans/so-i-gave-this-unified-cherny-*.md; see [[story-asset-rules]], [[explainer-meme-cadence]].
12-05: user called the final their best video ever; format packaged as [[3d-story-kit]] (copy in kits/3d-story-kit/examples/m1-air-still-good). Not uploaded yet.
