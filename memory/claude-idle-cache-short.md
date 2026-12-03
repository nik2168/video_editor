---
name: claude-idle-cache-short
description: 2026-10-18 Short "Never leave Claude Code idle for 1 hour" (55 s) — idle compaction (2.1.299) + 1h cache TTL, 40× cold cost; topic picked by me from live channel data; own Qwen voice
metadata:
  type: project
---

The user said "totally on you" for topic and script. I picked it from live channel data on 2026-10-18 (28 days):
- Mods Short: 35 s, 2,337 views, 75% retention.
- Top 5 skills: 1,404 views.
- SD Shorts: 45–188 views.

The lesson: new Claude Code features that touch every user, with a money or usage stake, at under about 50 s.

Slug `claude-idle-cache-short` (src/hyperframes/videos/, input/, output/, src/hyperframes/thumbnails/). It is a copy of [[claude-api-credits-short]], with 6 paragraphs and 4 scenes.

**Facts (official docs):**
- Opus 5.5 rates: $0.20/M cache hit, $8/M 1-hour cache write. For a 200K-token chat that is 4¢ warm vs $1.60 cold, so ×40.
- Idle compaction: 200K+ tokens, about 54 min idle. Turn it off in `/config` → Idle compaction (2.1.302).
- On usage credits the TTL drops to 5 min.

**What's on screen:**
- Real crops of code.claude.com/docs/en/costs, the platform prompt-caching pricing table, and the changelog.
- Real `/config` and `/usage` TUI text. I ran `claude` in a detached tmux pane in a scratch dir and used `capture-pane -e`. Colours are xterm 153 = #afd7ff and 246 = #949494; the captures are in assets/term/.

**Gotchas:**
- Qwen can't say "squashes": both Whisper models heard "causes it" twice. The line was reworded to "turns the whole chat into".
- Whisper medium tail: the CTA words were stamped at the file end. I transcribed the CTA alone (offset 51.6 s) and patched assets/timing.json by hand, which `vo.sh` would overwrite.
- Captions map cloud→Claude and high→hi.
- capture.cjs now supports "A>>B" phrases and records table `rows`.

**Output:** 55.5 s, -13.9 LUFS, thumbnail.png and upload.txt. Not uploaded.

**Thumbnail v2 (2026-10-18):** the user called the serif launch-card version "not the best" and gave me a free hand. I made `t-hi.html`, the hook as one picture: "typing “hi” cost" + a huge red $1.60, a tilted real-looking Claude Code prompt card with "❯ hi" ringed in yellow, a red 60:00 IDLE clock, 4¢ warm → $1.60 cold pills, and a yellow "40× after 1 hour idle" tag. Their verdict is pending.

**bg-jobs mod:** the user asked for live progress of background jobs inside Claude Code. It lives in the session dev-mods folder `~/.claude/dev-mods/595470f0-29fb-4b48-8e15-6a13da73f58a/bg-jobs`. It gives a pane, the status line, `/jobs`, and a chime when a job finishes. Not yet in the nik-mods marketplace, so other sessions won't load it.

Related: [[channel-strategy]], [[shorts-hooks-no-music]], [[natural-spoken-scripts]].
