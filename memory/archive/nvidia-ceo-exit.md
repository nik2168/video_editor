---
name: nvidia-ceo-exit
description: "2026-11-13 story video on Jensen Huang resigning as Nvidia CEO (spy-link + affair reports), layoffs format, Mark voice grouped takes, 3:29"
metadata:
  node_type: memory
  type: project
  originSessionId: b966dee6-98f2-42e5-aa8f-b6ffa4c9605e
  modified: 2026-11-12T19:07:32.406Z
---

Built 2026-11-13 the day after Huang resigned (8-K 12 Nov; Kress interim CEO, Harvey Jones first-ever chair). Project `src/hyperframes/videos/nvidia-ceo-exit` (rsync clone of layoffs-2026), script + scene plan + facts in `input/nvidia-ceo-exit/`, output `output/nvidia-ceo-exit/` (mp4 + en.srt). Workflow: Opus researched + drafted, user switched to Fable 5.2 to refine the script into `# SCENE` lines, then Opus executed from those.

- voice.py now groups sentences into ~170-char takes (GROUP) + 12/60 ms edge fades = natural Mark flow; total 3:29 (short of 4:00 target).
- Qwen contracted the quote "I am deeply sorry" → "I'm"; seed-reroll until whisper hears "I am" (MLX is deterministic per seed, seeds.json -1000 restores a previous take).
- Cue gotchas: whisper writes numbers as digits (25, 2013, $250, 3.6%) and "Megaspede"; cue off those spellings.
- Thin single-line captures need ev `w` ~2700 + `focus` phrase to be readable.
- Allegation wording: always reported/alleged; woman and VP unnamed. No Harvey Jones photo on Commons.
Upload kit + 3 thumbs (t1 NVIDIA CEO RESIGNS primary; sources src/hyperframes/thumbnails/nvidia-ceo-exit) done 11-13; not uploaded; AI disclosure included ([[ai-voice-disclosure]]). Related: [[layoffs-2026-longform]], [[story-asset-rules]].

**2026-11-17:** local files deleted permanently (output/tropical-nik-brand, otis-brand, paper-icons, nvidia-ceo-exit). Only on YouTube/channel; comet logo regenerable via kits/paper/logo/make_comet.py.
