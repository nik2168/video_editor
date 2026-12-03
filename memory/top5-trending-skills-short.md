---
name: top5-trending-skills-short
description: "2026-10-07 Short 'Top 5 trending Claude skills' (58 s) from a user-shared leaderboard image; copy of the 5-MCP v2 pipeline; task-progress mod installed project-scope"
metadata:
  type: project
---

Slug `top5-trending-skills-short` (src/hyperframes/videos/, input/, output/, src/hyperframes/thumbnails/). Image listed 10 skills; user cut it to top 5 (UI Taste, Design Mobile Apps, iOS Design, Find Skills, Reddit Automation) and supplied the final script, with "explain each more naturally". Built by copying [[5-mcp-servers-short]] (v2 look, not v1), rewriting the 5 scene cards in `build/scenes.src.html`, adding a install-count chip per scene.

**How to apply:** `build/vo.sh <7 absolute take paths>` now does trim/join/clean/whisper/timing.json in one go (timing.mjs); pass ABSOLUTE paths. Real marks: GitHub avatars (Leonxlnx, ceorkm), Simple Icons (apple, vercel, reddit, airbnb, spotify, revolut). Install numbers come from the image only; Reddit Automation needs Composio.

**Mod:** user asked for the task-progress mod (from [[claude-code-mods-longform]], source ~/mods/task-progress) in this workspace. Wrapped in local marketplace `nik-mods` (~/mods/.claude-plugin/marketplace.json) and installed `--scope project` (enabledPlugins in repo .claude/settings.json). Needs /reload-plugins or a new session to show.
