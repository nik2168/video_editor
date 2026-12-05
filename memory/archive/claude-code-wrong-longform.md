---
name: claude-code-wrong-longform
description: "2026-11-19 Code Nik paper-mode long-form \"You're using Claude Code wrong\" — ~8 min, one running example, 6 user points + /usage; Claude records all footage"
metadata:
  node_type: memory
  type: project
  originSessionId: fe308cc4-b74b-4f32-8262-451a8a6ee5bf
  modified: 2026-11-19T13:24:29.954Z
---

Started 2026-11-19 while a peer session built [[anthropic-ipo-story]]. Plan: ~/.claude/plans/claude-opus-is-cooking-parsed-wadler.md. Slug `claude-code-wrong` (input/claude-code-wrong/).

User decisions: paper-mode look like [[otis-5-mac-apps]] (clean theme, own voice); ~8 min (~1,700 words); ONE running example (ship a small web feature end to end) through all chapters; content = big model delegates to Haiku/Sonnet subagents + peer sessions, parallel research subagents, Claude in Chrome manual QA, emulator control via computer use, scheduling (/loop, /schedule) + Remote Control from phone, status line (model/branch/cache) + `/usage`. User declined my extras (skills/memory, worktrees/hooks, plan mode/code review, workflows). Claude records ALL footage (phone shots = mockups).

Flow: verify facts via docs → facts.md → script v1 → user review → capture → build.

Related: [[paper-mode-skill]], [[delegation-by-model]], [[claude-idle-cache-short]]

11-19: facts.md (docs-verified; Android emulator + "live" /usage UNCONFIRMED → left out; Explore is NOT Haiku by default; git branch not a statusline field) + script v1 (1,431 words ≈ 6:45, placeholders [TIME/COST A/B] + real bugs from our own recorded run) in input/claude-code-wrong/. Awaiting user review.

11-19 eve BUILD: user final script + spoken lead-ins (headings on-screen only, corner badge `app.intro:false`); NO screen recording → kit gained `term` shot (animated Claude Code TUI, panes/typing/tools/status/zoom, JetBrains Mono) + `mock` shot (HTML fragment + cued ops; assets/mock chrome-signup / android-emu / phone-rc / cache-timer). Stock = 13 Mixkit clips (Pexels/Pixabay 403 to curl). Music Easy Lemon (hook only + tail). Voice 5:18 own voice; voice.py section ids HOOK/1..6/OUTRO (join fixed). ASR: Claude→"cloud", I've→"i have", whisper put first sentence at 0 s → word_fix.json. Full 1080p draft rendering → output/claude-code-wrong/. SFX pass not done.
11-19 23:09 v1 RENDERED output/claude-code-wrong/claude-code-wrong-1080p-v1.mp4 (5:19, -14 LUFS, 70 shots, 24 soft SFX via build/sfx.py: Otis typing stem under term typing, pop on badge/reveal, swish on zoom). "drops a lot" re-voiced (2-01 said "load"). Awaiting user watch; 4K final + upload kit + thumbnail after approval.
11-19 user: "its good lets ship it". Kit in output/claude-code-wrong: upload.txt (title "You're Using Claude Code Wrong (6 Fixes That Save Tokens)", chapters ON for this one), .srt (195 cues), thumbnail.png (2560x1440; SAME WORK / 80× / CHEAPER + Fable $8 → Haiku $0.10 terminal cards; HTML src/hyperframes/thumbnails/claude-code-wrong, shot via NODE_PATH=~/.npm/_npx/680782267f498b1c/node_modules node shot.cjs), render-4k-progress.sh. 4K render running → claude-code-wrong-4k.mp4.
11-19 thumbnail: user rejected the text "80× CHEAPER" one ("need otis level"). FINAL = t2-statusline-pull.html → output/claude-code-wrong/thumbnail.jpg (4K, <2 MB): Otis grammar (paper white, no text, Claude Code window with its status line pulled out by closed-hand cursor, real macOS dock icons exported via JXA NSWorkspace iconForFile: Finder/Terminal/Claude(popped)/Chrome/iPhone Mirroring). Lesson: Code Nik paper-mode thumbs = Otis grammar, not text-heavy.
11-19 late: user replaced t2 with their ref (reziee "Top 1% Actually Use macOS": dark, huge logo, sticker glyphs, dock). FINAL thumbnail = t3-dark-claude.html → output thumbnail.jpg. Official Claude app icon = icons/claude-app.png (1024, from Claude.dmg electron.icns via iconutil; dmg URL storage.googleapis.com/osprey-downloads-.../nest/Claude.dmg; simple-icons/Wikimedia marks are NOT the app icon). 4K final done: claude-code-wrong-4k.mp4 (226 MB, -14 LUFS). Kit complete.
