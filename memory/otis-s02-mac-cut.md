---
name: otis-s02-mac-cut
description: 2026-11-27 Otis Short "Mac has no cut and paste?" (Cmd+C then Cmd+Option+V), 22.1 s 9:16 60 fps, own A-roll opener + 0.6B clone voice; preview rendered, awaiting watch
metadata:
  type: project
---
Picked from public numbers (MacMost habit-fix / hidden-Finder Shorts 8-18x median; Otis apps 1.8K > M1 1K). Next in series: "Enter renames" (#2), hidden files Cmd+Shift+. (#3), same Finder footage.
- Project src/hyperframes/videos/otis-s02-mac-cut, output videos/otis-s02-mac-cut/{otis-s02-mac-cut.mp4, upload.txt, iterations/}.
- User choices: open on own face with own voice (finder A-roll 72.60-76.05 "here's the one that confuses everyone coming from Windows"), camera in LOWER 50% with icon card (Windows ctrl+x ✓ vs Finder cmd+x ✗ + hook text) on top 50% (aroll side [0,960,1080,960], area [0,0,1080,960]); then recordings + clone voice.
- Voice: user said use Qwen **0.6B** clone (1.7B weights missing from HF cache, user refused the re-download 11-27).
- Render came out -12.2 LUFS; post gain to ~-13/-14.
Related: [[otis-finder-tips]], [[otis-shorts]], [[shorts-feed-packaging]]
**v2 (11-27, user):** user rewrote script (videos/otis-s02-mac-cut/script-user.txt; grammar-only fix in script.txt, ends "So that is why" looping into the face opener); NO screen recordings: visuals are a code-drawn macOS desktop (mock/index.html, own HF comp 1920x1200 on vo.wav time, rendered to assets/rec/mock.mp4, then floated through the otis kit with cam/spot/keys); cam only in the first scene; voice natural = TEMPO_LO/HI 1.0 (no atempo). build/shots.py regenerates the shot list from words.json. Final videos/otis-s02-mac-cut/otis-s02-mac-cut.mp4 24.7 s, v1 kept in iterations/.
**v4 voice (11-27):** "make the voice natural, same 0.6B": whole script as ONE generate call per seed (build/candidates.py seeds..., no group joins, no atempo), Whisper-checked; seeds 11/101 babbled extra words; picked seed 47 (4.78 syl/s, clean). Mock is now cue-driven: build/mockcues.py (words.json -> mock/cues.js) so a re-voice only needs align → mockcues → render mock → shots.py → assemble → render. Final 22.5 s −14.0 LUFS.
