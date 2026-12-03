---
name: reference-style-recreation
description: "How the user asks for \"recreate exactly like this reference video\" and what they chose (2026-09-30, sonnet-5-5-launch from ref_video.mp4)"
metadata:
  node_type: memory
  type: project
  originSessionId: 5d4e711e-0d38-4cd7-9c89-6453fa43e789
  modified: 2026-09-30T16:26:30.472Z
---

On 2026-09-30 the user dropped `ref_video.mp4` in the workspace root and asked to "recreate the sonnet 5.5 video exactly as per the reference … same kind of sound effects, bg music". The reference was ElevenLabs' "ElevenAgents" launch film (720×720, 60 s, narrated).

When asked, they chose:
- **Voice:** keep their own existing memo (not a new script, not TTS).
- **Format:** square 1080×1080 like the reference, not their usual 1080×1920 Short.
- **Look:** the reference's motion language recoloured to the subject's brand (Claude clay), not the reference's own palette.

The result is `src/hyperframes/videos/sonnet-5-5-launch` (39 s).

- **Result:** they liked it ("its good") and asked to save the workflow as a skill. That's `~/.claude/skills/launch-film-video`, with the scene library, gotchas, audio recipe, scripts, and templates copied from this project.
- **Thumbnails:** they asked for launch-theme thumbnails matching the video instead of the dark #0d1117 style. Sources are in `src/hyperframes/thumbnails/sonnet-5-5-launch/l1–l4`.

**Why:** they want polished "launch film" production value on their news Shorts. "Exact" means the same style, pacing and sound design, not copied assets.

**How to apply:**
- For a reference-style request, analyse the reference first:
  - 1–2 fps contact sheets
  - `hyperframes transcribe` to detect narration
  - `src/tools/deep-filter -D` to split the voice, then subtract it to get a music+SFX residual
  - band energy and onset periodicity of that residual
- Then ask about voice, aspect and palette.
- Never reuse the reference's own music or SFX (copyright, Content ID).
- To match the music, score CC BY candidates from incompetech's `pieces.json` against the residual's band balance and beat strength.
- Pre-mix dense UI SFX into one stem from a cue-list script (`assets/sfx/build-sfx.py`) instead of 200 `<audio>` tags.

Related: [[youtube-hyperframes-workflow]], [[shorts-natural-edit-style]]
