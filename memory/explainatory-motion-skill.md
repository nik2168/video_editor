---
name: explainatory-motion-skill
description: 2026-10-30 /explainatory-motion skill + kit (src/hyperframes/kits/explainatory-motion) — the jensen-myth-v2 3D diorama style for Shorts (9:16) AND long-form (16:9); shot lists keyed by spoken phrases
metadata:
  type: project
---
2026-10-30: the user asked to turn the [[jensen-myth-short]] v2 style into a skill like story-mode, usable for both Shorts and long videos.

**Their decisions:**
- Name `explainatory-motion`, spelled as they typed it.
- The bed runs throughout long videos too, ducked under the voice: calm bars between reveals, drop-down → boost at every chapter reveal.
- A general style, with the myth-bust hook as the default template.
- Build: the skill and kit with compile/lint/audio checks, no proof renders.

**Where things live:**
- Skill: `.claude/skills/explainatory-motion/` (SKILL, script, edit, sound, refs/README with every gotcha, `examples/jensen-short` shot list, `qa.py`).
- Kit: `src/hyperframes/kits/explainatory-motion/`: `new.py`, `align.py` (3-ASR fusion plus `word_fix.json`), `rig.py` (bobblehead, OpenCV<5), `assemble.py`, `em.js`, `em.css`, `sound.py`, `textures.py`, `voice_template.py`, and `sfx/` + `tex/` with credits.

**Verified 2026-10-30:**
- `align.py` reproduced the v2 `words.json` exactly.
- The 9:16 Jensen example and a 16:9 two-section test both pass `hyperframes check` with ok:true.
- `sound.py` reached −14.0 LUFS, and `qa.py` found a drop → boost at both reveals.
- No video has been rendered from the kit yet.

**How to apply:** for this look, use `/explainatory-motion`; don't hand-write `anim.js` again. When a video needs a new set, add it to the kit's `SETS` and `FX` and document it in `edit.md`.

Related: [[story-mode]], [[shorts-hooks-no-music]] (overridden for this style), [[voice-tts-tooling]]
