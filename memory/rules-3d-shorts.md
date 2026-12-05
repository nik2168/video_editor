---
name: rules-3d-shorts
description: CURRENT rules for Three.js 3D Shorts/films (Tropical Nik, Cosmic Nik, Yoin): kit, models, look, camera, characters, captions
metadata:
  type: feedback
---

Current truth for 3D videos, rebuilt 2026-12-05. Cross-channel rules (voice Mark, ~184 wpm, music only emotional, 50 s–1:10) are in [[rules-all]].

**Why:** the 3D review notes were spread over ~25 video logs; the same first-draft faults (dark, stiff hands, fast camera) kept costing a round.
**How to apply:** check every line on stills before sending a preview.

## Build
- Start in `src/hyperframes/kits/3d-kit` via /3d-kit-skill; read `.claude/skills/3d-kit-skill/PLAYBOOK.md` ([[3d-kit]]).
- Downloaded real models first, never hand-built hero objects ([[3d-real-models-first]], [[armor-bullets-models]], [[realistic-characters]]).
- Tests = 3–4 s at 30 fps; final 1080p60, no motion blur, keep DOF ([[3d-kit]]).
- No `//` mid-line in the one-line scene files ([[dense-js-comment-swallow]]).
- Realism stays in Three.js, not Blender ([[film-look-kit]]).

## Look
- Bright daytime, crisp, camera-side light on people, one sun + real shadows across scenes ([[rushborn-3d-short-look]], [[3d-short-review-notes-bhh]], [[slow-mo-camera-gentle]]).
- Space objects look like real NASA / research imagery; real photos for the proof part ([[real-proof-for-explanations]]).
- No intro on Tropical Nik / Cosmic Nik ([[rushborn-intro]]).

## Camera and characters
- Camera always moves but gently; slow-mo/frozen parts within a few metres, low-passed, no shake, longer holds ([[slow-mo-camera-gentle]]).
- Natural hands (held things on the palm side), slow exact gaze, no T-pose, small face morphs, ¾ view ([[3d-short-review-notes-bhh]]).

## On screen
- Captions 1–2 words, white with dark outline, low in the safe zone; white arrows; speedometer instead of speed text; minimal text ([[rushborn-3d-short-look]], [[shorts-safe-zone]]).
- Yoin series: 2-word captions with coloured 2nd word, red-shirt hero, "Congratulations" payoff ([[yoin-channel]]).

## Channel
- Tropical Nik = Yoin 3D; Cosmic Nik = plane/space/true-story 3D ([[channel-content-map]]).
- Ideas: [[tropical-nik-shorts-ideas]], [[true-story-shorts-backlog]]. Hit references (code in `kits/3d-kit/examples/`): giant-light (1.7M), time-freeze, BA 5390, Alkemade — logs in `memory/archive/`.
