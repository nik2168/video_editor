---
name: rules-all
description: CURRENT cross-channel rules (voice Mark, ~184 wpm, music only emotional, Shorts 50 s–1:10); wins over older notes
metadata:
  type: feedback
---

Current truth for every channel, rebuilt 2026-12-05 from the newest note on each point. Read this first, then the format file: [[rules-3d-shorts]], [[rules-code-nik]], [[rules-otis]]. If an older note disagrees, this file wins; if the user says something new, update this file in the same turn.

**Why:** the notes had piled up contradictions (voice, music, SFX, pace, thumbnails) and agents picked whichever note they read first.
**How to apply:** each line names its source note; open it for detail.

## Decisions (user, 2026-12-05)
- **Voice = Mark by default on all channels.** `VOICE=mark SEED=7`, Qwen3-TTS **0.6B Base** clone ([[clone-voice-0-6b-only]]), ONE take ([[voice-single-take]]), then ×0.82 atempo and silences from `config/scripts/gaps.py` (tornado-boy recipe, [[tornado-boy-short]]). Supersedes Michael ([[tropical-nik-voice-michael]]) and own-voice-primary ([[primary-voice]]). Exception, open: Yoin series used Kokoro am_puck 1.25 ([[yoin-channel]]) — ask before switching it.
- **Pace = tornado-boy:** 160 words in 52.2 s ≈ **184 wpm (≈3.1 words/s) including pauses**. Measure with words.json before showing a take.
- **Music:** only on emotional / story-feeling pieces (e.g. [[two-words-reel]] piano). None on news, explainers, reviews, story-mode tech videos.
- **Shorts length:** **50 s – 1:10** by default.

## Script (every format)
- Complete spoken sentences with connectors; no clipped fragment beats ([[natural-spoken-scripts]]).
- Name the thing first, one straight line, caveats off the voice ([[ref-script-flow]]); corrections = one short sentence ([[corrections-spoken-simply]]).
- User's own script: fix grammar + marked facts only, keep their lines ([[edit-only-what-asked]]).
- Run /humanizer before showing a script ([[humanizer-skill]]). Generic, industry-wide framing unless the topic is the product ([[generic-explanations]]).
- Shorts hook: concrete number + real stake at frame 0 ([[shorts-hooks-no-music]]).

## Sound
- SFX sparse and soft: whooshes, real footsteps/foley; no bright ticks, pings, sparkles, stamps, bass hits ([[soft-sfx-preference]], [[story-asset-rules]]). Older "whoosh on every cut, tick on counts" in [[edit-style-v2]] is superseded.
- Real recorded SFX via /real-sfx; CC0 / credited.
- Master −14 LUFS, true peak ≤ −1 dBTP.

## Visuals and assets
- Real assets fill the frame; real logos, real UI, real proof for any claim ([[edit-style-v2]] shot grammar, [[real-proof-for-explanations]]).
- Every meme / stock / cutout / photo ONCE per video; never surprised-Pikachu or skeptical-kid; real (non-AI) stock only ([[story-asset-rules]]).
- 9:16 safe zone: text/key props in y 180–1440, x < 920 ([[shorts-safe-zone]]).
- New look → 60 s look sample approved before the full build ([[feedback-m1-v3-look-approved]], [[otis-ref-exact-style]]).
- Copy a reference exactly when given one; don't add own colours/captions ([[otis-ref-exact-style]], [[reference-style-recreation]]).

## Packaging and upload
- Thumbnails: one clear pick, no A/B ([[no-ab-thumbnail-tests]]); research the niche leaders first ([[thumbnail-research-first]], its "3 for Test & compare" part is superseded). Story/news style = [[thumbnail-pp-style]].
- Shorts: feed-first packaging ([[shorts-feed-packaging]]).
- No AI / synthetic disclosure anywhere ([[ai-voice-disclosure]]).
- Channel by content: [[channel-content-map]]. Publish 7:30 PM IST ([[publish-timing]]).

## Workflow
- Before delivery: `make qa SLUG=<slug>` (src/tools/qa.py); `make upload` refuses a failed QA. Intended blacks go in `config/qa.json`.
- Every file for a video in `videos/<slug>/` ([[videos-folder-layout]]); old `input/`/`output/` paths in notes and kits mean that folder.
- Paste `src/tools/render-progress.sh` when a render starts ([[render-progress-command]]).
- One heavy ML/render job at a time on the 8 GB M1 ([[no-parallel-ml-jobs]]). Free tools only ([[free-tools-only]]).
- Never message a peer session without the user's approval ([[peer-messages-need-approval]]).
- Memory lives only in this repo's `memory/` and is committed (see AGENTS.md step 3, [[memory-in-repo]]).
