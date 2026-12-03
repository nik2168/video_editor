---
name: story-mode
description: "2026-10-24 story long-forms = /story-mode skill (\"The Tech Report\"), built from a Fireship-first study of 11 refs; 5 user decisions; Latticx playbook v1 retired to .claude/old_skills/"
metadata:
  node_type: memory
  type: feedback
  originSessionId: df11370f-eb9b-4c97-9580-348715a21c45
  modified: 2026-10-23T18:56:51.509Z
---

On 2026-10-24 the user collected 11 reference videos in `reference_folder/story_refs/` (Fireship ×6,
Code Bear ×2, Awesome ×3). They asked for a careful study, focused on Fireship, turned into a skill.
It's the project skill `/story-mode` (`.claude/skills/story-mode/`: SKILL.md, script.md, edit.md,
packaging.md, refs/, study.py).

**2026-11-07 override:** the series name "The Tech Report" is retired everywhere (skill, kit, voice.md, scripts, thumbs, tags, playlists). Story videos use the CODE; dark intro (`intro/code-intro-dark.mp4`, 6.4 s) right after the cold open as a `# CLIP code-intro-dark` + `qc` shot, nothing spoken; sign-off "So that's what actually happened. Thanks for watching, and I'll see you in the next one."; no thumbnail badge. Kit `ident` type removed. Old rendered projects left untouched. Decision 4/5 below is superseded.

**The user's decisions (don't re-ask):**
1. **Humor:** clean Fireship wit, a laugh beat every 15–25 s. No drug, sex, ethnicity, disability or
   insult jokes.
2. **Clips:** the subject's own quote clips play with audio (8 s or less, 1–3 per video). Meme and
   movie clips stay silent and 3 s or less.
3. **Look:** a black Fireship canvas with no running captions. The captions go up as a CC track.
4. **Series = "The Tech Report"**, with **our own calm, explanatory identity**.
   - The user's words: "the tech report should not start like fireship, we need our uniqueness…
     explanatory type, calm, simple and pleasant… it should not feel like it's similar to fireship".
   - Ident: a calm title card.
   - Spoken ident: "Welcome to The Tech Report. Let's slow down and look at what actually happened."
   - Sign-off: "So that's what actually happened. Thanks for watching The Tech Report, and I'll see
     you in the next one."
   - A wordmark badge on thumbnails.
5. **Scope:** only the ident, sign-off and badge are ours. Thumbnail palette, fonts and labels follow
   Fireship (Lilita One, cream `#F7F1D7`, red `#EC213F` on `#242021`). Never copy his catchphrases or
   gags (the list is in SKILL.md).

**Why:** the story long-forms were working. The user wants Fireship-level craft without looking like
a Fireship clone.

**How to apply:** for any story video, invoke `/story-mode` and follow its gates (script, then
style test).
- Archived and not to be used: the Latticx playbook v1 (charcoal + word captions), the old thumbnail
  styles, and the old project memories. They're all in `.claude/old_skills/story-longform-v1/`.
- A peer session's quick Fireship notes stay at `docs/story-refs/fireship-notes.md`. The skill
  supersedes them.

Related: [[story-videos-log]], [[natural-spoken-scripts]], [[generic-explanations]], [[edit-style-v2]], [[channel-strategy]].
