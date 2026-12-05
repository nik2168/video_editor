---
name: 3d-story-kit
description: 2026-12-05 channel-neutral 3d-story-kit + /3d-story-skill built from the M1 Air film; 16:9 long-form only; M1 = gold standard
metadata:
  type: project
---
User called [[m1-air-still-good]] "the best I have ever seen… watched till the end and enjoyed every second" and asked for a common skill + kit for that format, named 3d-story-kit / 3d-story-skill, not tied to any channel, written so a future Codex/ChatGPT session can work from it cold.
- Kit: src/hyperframes/kits/3d-story-kit (new.py scaffold, build/ scripts take the project dir first and read build/video.json, film/ shared browser code via a film/kit symlink, template/, examples/m1-air-still-good/ read-only).
- Skill: .claude/skills/3d-story-skill (SKILL.md + script/edit/three/sources/sound/qa.md + refs/ with ref-B frame sheet). AGENTS.md routing row added.
- Scope decision (user): 16:9 long-form only; 9:16 deferred until a Short is actually needed.
- Verified 12-05: kit timing == m1 timeline; 15 re-cut pieces identical or 55–62 dB PSNR (WebGL/encoder noise); kit mix sample-identical; fresh scaffold renders all 12 cards + demo; m1 files untouched.
**Why:** the M1 film is the user's favourite; future videos in this look should start from the kit, not from copying the m1 project.
**How to apply:** route "3d story / like the M1 video / hardware-history explainer" to /3d-story-skill; extend the kit with options that keep the default behaviour, then run the parity check in its README.
