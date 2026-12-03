---
name: youtube-agent-skills
description: 2026-10-19 installed Jakeschincariol/youtube-agent-skill (11 yt-* skills) project-local in .claude/skills; voice.md at ~/.claude/youtube/voice.md
metadata:
  type: reference
---

On 2026-10-19 we installed https://github.com/Jakeschincariol/youtube-agent-skill (MIT) into `.claude/skills/yt-*`: yt-script, package, edit, shorts, chapters, retention, viral, seo, comment, plan and audit. Each skill reads `~/.claude/youtube/voice.md`, which we inferred from approved scripts and the rules in [[natural-spoken-scripts]], [[professor-tone-scripts]] and [[shorts-hooks-no-music]].

Gotchas:
- chapters.py and deadair.py only read SRT/VTT or Whisper `{"segments":[]}`. Our HyperFrames `*-words.json` is a flat list, which they reject, so convert it or use section boundaries.
- hookscore.py is a heuristic. Our approved bidding hook scored 34 (WEAK, "Unclassified"), so don't let it override user-approved hooks.
- Where yt-script disagrees with our own script rules, ours win.
