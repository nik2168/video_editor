---
name: claude-plugins-short
description: "2026-10-05 claude-plugins-short (87 s) v2 visual rework: real /plugin + Blast Radius footage from input/claude-code-mods-clips replaced small text cards; reusable footage map"
metadata:
  node_type: memory
  type: project
  originSessionId: 0ecc6b17-e3a8-4280-86f5-7b912194bb5f
  modified: 2026-10-05T16:34:11.488Z
---

On 2026-10-05 the user said the visuals in `claude-plugins-short` (1080x1920, 87.4 s, Qwen Brian-clone voice) were "not up to the mark". They had already approved the script and voice. v1 used small dark text cards with the bottom ~45% of the frame empty, and an unreadable cropped Blast Radius still. v1 is archived as `output/claude-plugins-short/archive/claude-plugins-short-v1.mp4`, with `build/zone-v1.html` and `build/index-v1.html` kept in the project.

v2 rewrote `compositions/zone.html` in the blast-short style: one 1000x1180 window under the caption band, a camera with z ≥ 1.15 clamped to the media, and annotations from claude-mods-short (rings, highlighter, chips). The music bed was dropped (see [[shorts-hooks-no-music]]).

**Real footage that covers plugin topics** (`input/claude-code-mods-clips`, 1920x1080):
- `r4-replay-diff.mp4` @73 s: the `/plugin` Discover tab. It shows 2437 plugins, frontend-design, code-review, and "context7 · MCP server".
- `r4-replay-diff.mp4` @75.5 s: the Installed tab.
- `r3-blast-radius.mp4` @34 s: the Clawd header, `/plugin install blast-radius`, the `run rm -rf build` prompt, and the "Tip: Run /install-slack-app to use Claude in Slack" line.
- `r3-blast-radius.mp4` 39.45–44.85 s: the Blast Radius panel is up. Cancel is pressed at 44.85 s. "The command didn't run" appears at ~47.7 s.
- `build/clips.sh` cuts all of these.

**Other real sources:**
- ponytail SKILL.md: `~/.claude/plugins/cache/ponytail/ponytail/4.12.0/skills/ponytail/SKILL.md`.
- blast-radius mod source: `~/claude-code-playground/claude-code/mods/blast-radius/hooks/blast-radius.mjs`. It is `.mjs`, not TypeScript.
- Brand marks: Simple Icons from jsdelivr.

`gh pr list -R anthropics/claude-code` returns internal-looking PRs, so don't put it on screen.

**How to apply:** for any future Claude Code plugins/mods video, start from these timecodes instead of re-recording. Measure text boxes with a numpy band scan on the still; eyeballing scaled images was off by ~80 px. Related: [[shorts-natural-edit-style]], [[claude-mods-short]].
