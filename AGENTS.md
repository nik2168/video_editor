# video_editor

Codex and Claude Code work from the same production skills, kits, assets, references, and creator feedback in this workspace. Use the user's current brief to choose the workflow and apply the matching channel or series rules.

## Before starting a video

1. Read the applicable project instructions, including `src/hyperframes/AGENTS.md` for HyperFrames and any closer `AGENTS.md` or `CLAUDE.md` in the project being worked on. Use the build commands and version pins of the chosen project.
2. Use the repo's skills in `.claude/skills/<name>/SKILL.md`. The existing `.agents/skills` symlink exposes these same files to Codex. Read the repo copy directly if skill discovery misses it or offers a generic copy with the same name. For HyperFrames production, start with `hyperframes` and the matching production skill.
3. Read `memory/rules-all.md` and your format's rules file (`rules-3d-shorts.md`, `rules-code-nik.md`, `rules-otis.md`) first: they hold the current decisions and win over older notes. Then read the relevant entries in `memory/MEMORY.md` (in this repo) and follow their linked notes. On this Mac, `~/.claude/projects/-Users-nikhilkoshal-Documents-video-editor/memory` is a symlink to that folder. Past video logs are in `memory/archive/`; grep there by slug when a video is referenced. Apply the latest relevant user feedback and distinguish it from drafts and observations. When the user decides something that changes a rule, update the rules file in the same turn. The channel voice profile is `memory/youtube-voice.md`. Keep credentials and API keys out of repo files.

   **Memory goes only in this repo, tracked in git.** Every agent (Claude, Codex, subagents, cloud or peer sessions) saves memory as `memory/<slug>.md` (frontmatter: name, description, metadata.type) with a one-line entry under ~150 characters in `memory/MEMORY.md`, updating an existing note instead of duplicating it. Never use a tool's own memory store (Codex memories, `~/.claude` outside the symlink). At the end of a task that changed memory, commit only that folder: `git add -A memory && git commit -m "memory: <slug>" -- memory`. Never push while the GitHub repo is public.
4. Find the requested reference and inspect actual frames and timing before building. Look for its source, script, and production notes as well as the render. Use `docs/`, `ref_video/`, `video_ref/`, `backup/`, and `old_backup/` where relevant. Preserve the visual and editorial traits the user asked to carry forward.

## Production routing

| Work | Repo skill | Shared kit |
| --- | --- | --- |
| Tropical Nik or Cosmic Nik Three.js, including survival, inventions, and pyramid-style Shorts | `3d-kit-skill` | `src/hyperframes/kits/3d-kit` |
| Code Nik story long-form | `story-mode` | `src/hyperframes/kits/story` |
| Code Nik paper-mode app reviews | `paper-mode` | `src/hyperframes/kits/paper` |
| Code Nik Jensen-style 3D motion graphics | `explainatory-motion` | `src/hyperframes/kits/explainatory-motion` |
| Otis videos | `otis-kit-skill` | `src/hyperframes/kits/otis-kit` |
| 3D story documentary-explainer, 16:9, any channel (the M1 Air film's look) | `3d-story-skill` | `src/hyperframes/kits/3d-story-kit` |

For scripts, packaging, and real sound effects, use the corresponding repo skills (`yt-script`, `yt-package`, `real-sfx`) when relevant. Reuse the existing assets under `src/assets/` and the media and tools identified by the chosen skill. Extend shared kit code via options that preserve existing behavior. Follow the selected workflow's review and approval points.

## Three.js Shorts

- Read `.claude/skills/3d-kit-skill/PLAYBOOK.md` before building: real downloaded models first (no hand-built hero objects), then camera, light and animation; cloud sessions follow its §9. Code from the hit videos is in `src/hyperframes/kits/3d-kit/examples/`.
- Read `src/hyperframes/kits/3d-kit/js/stage.js` and the kit template. Use the kit's scaffold, shared Three.js assets, shot camera, smoke test, and renderer as the production path for new work in this format.
- For the pyramid style, use the render and script in `backup/videos/yoin-pyramids/`, the source in `backup/src/hyperframes/videos/yoin-pyramids/`, and the `yoin-channel.md` memory. Its approved look uses bright low-poly scenes, a recurring red-shirt hero, a moving camera, and bold two-word captions with a colored second word. Its script uses second-person escalation and a “Congratulations” payoff. Use the series-specific voice and sound choices from that note. For other 3D Shorts, check the applicable look, safe zones, current voice preferences, and rules for showing real evidence.
- Keep the camera and animation seekable. Run heavy jobs one at a time through the kit, test looks in 3–4-second clips at 30 fps, and follow the kit's 1080p60 final and no-motion-blur rules. Review actual frames and sound at the story beats before delivery.

## Before delivery (every format)

Run `make qa SLUG=<slug>` on the final MP4 and fix what fails. It checks loudness (−14 LUFS ±1, true peak ≤ −1 dBTP), resolution and fps, black and frozen stretches, 9:16 length (50 s – 1:10), and credits, and it writes a contact sheet to `videos/<slug>/iterations/qa-sheet.jpg`. `make upload` refuses a video whose QA failed (`SKIP_QA=1` only with the user's OK). A deliberate cut to black is listed in `videos/<slug>/config/qa.json` as `{"allow_black": [[from_s, to_s]]}`. Then look at the contact sheet and listen at the story beats yourself; the gate catches technical faults, not taste. A skill's own checklist adds to this one.

## Workspace layout

- Keep editable compositions under `src/hyperframes/videos/<slug>/` and deliverables under `videos/<slug>/`, using the same slug. Store drafts and previews in `iterations/`, source media in `assets/`, and facts, credits, and cues in `config/`.
- Resolve legacy `input/<slug>/` and `output/<slug>/` examples to the current `videos/<slug>/` layout. Check archive paths and asset links before restoring or updating old projects.
