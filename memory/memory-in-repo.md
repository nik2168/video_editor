---
name: memory-in-repo
description: 2026-12-03 memory lives in repo memory/ (symlinked from ~/.claude), push only while GitHub repo is private
metadata:
  type: project
---

User decision 2026-12-03: all memory goes in the repo's `memory/` folder so Codex and cloud agents can read it. `~/.claude/projects/-Users-nikhilkoshal-Documents-video-editor/memory` and `~/.claude/youtube/voice.md` are symlinks into it. Backup of the pre-move folder: `~/.claude/memory-backup-20261203`.

**Why:** the user wants Codex, Claude cloud and other machines to see the same notes and skills.

**How to apply:** never push `memory/` while `gh repo view --json visibility` says PUBLIC. Keep credentials out of notes. Keep MEMORY.md index lines under ~150 characters (24.4 KB limit). Only production skills go in `.claude/skills`, not remotion-*, kimi-webbridge or synced.
