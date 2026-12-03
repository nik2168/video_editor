---
name: paper-mode-skill
description: "2026-11-10 /paper-mode skill + src/hyperframes/kits/paper for Rogi-style \"this app fixes X\" videos (phrase cards + spotlit recordings + card panels); first video Vorssaint not started"
metadata:
  node_type: memory
  type: project
  originSessionId: 81af4dfe-d5a7-492f-8dfa-39f11e316cbb
  modified: 2026-11-10T06:52:39.966Z
---

2026-11-10: user gave Rogi's "This App Fixes MacOS" (ref_video/, 5:04, 1.03M views, reviews the free Mac app Vorssaint) and asked first to recreate it, then for a reusable **skill + kit** "for these kind of videos", with 7 extra style screenshots (`~/Desktop/ref_style`, white card panels, periwinkle accent) and the same video's YouTube page as the packaging reference.

**Built:** `.claude/skills/paper-mode/` (SKILL, script, capture, edit, packaging, refs/ with sheets, transcript, cuts, panels, thumb) and `src/hyperframes/kits/paper/` (new.py, assemble.py, paper.css/js, thumb.py, 30 Lucide icons). Shot lists in `build/shotlists/*.json` → assemble. Gallery test: `new.py paper-gallery --demo`; render at `output/paper-gallery/paper-gallery.mp4`. Fonts added to `src/assets/fonts`: Tinos 700, Fraunces, DM Sans, Antonio.

**Decisions:** same app, own script and recordings; near-exact look; `nikhils-personal-voice`, about 5 min 16:9. Ref runs ~225 wpm / 22 tools; ours 170–175 wpm so 14–16 tools. No face camera: panel tiles hold recordings.

**Not yet decided by the user (my or the docs agent's defaults):** names `paper-mode` / `paper`; closing ask = comment question + calm sign-off; thumbnail word must differ from the ref's "Finally."; tags 8–12 although the ref has none.

**Next:** the Vorssaint video. Needs the user to install it (`brew install --cask vorssaint`), say which tools they use, and record takes. Script approval, then chapter 1 as the look gate.

**Gotchas:** `<video data-start>` can't sit in a timed parent, so recordings are siblings of their shot and share the camera transform; EM `align.py` now also reads `build/paper.json`; in 9:16 a tiled panel holds one card.

Related: [[macos-lane]], [[reference-style-recreation]], [[fable-5-2-short]], [[explainatory-motion-skill]]
