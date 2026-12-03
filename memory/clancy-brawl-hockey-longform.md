---
name: clancy-brawl-hockey-longform
description: "2026-10-20 first gaming long-form (Brawl Stars Clancy, Brawl Hockey comeback 0-2 to 3-2) RENDERED 3:13; Rushborn look, own Qwen voice, awaiting user listen + thumbnail"
metadata:
  node_type: memory
  type: project
  originSessionId: ea741f54-26c4-41e3-9a06-f92a84218a1b
  modified: 2026-10-20T16:40:54.042Z
---

3:13 16:9 English story long-form for the 13.3K gaming channel (Rushborn lane), test of gaming content. Slug `clancy-brawl-hockey-comeback`; project `src/hyperframes/videos/clancy-brawl-hockey-comeback`, inputs + script/TIMECODES in `input/clancy_brawl_stars_video/`, master `output/clancy-brawl-hockey-comeback/clancy-brawl-hockey-comeback.mp4` (-14 LUFS), upload kit `.upload.txt` beside it.

- Pipeline: `build/make.py` (shot lists, cues = spoken phrases) -> `words.py` (Whisper small) -> `assemble.py` -> `sfx.py` -> `music.py` -> render `-w 2` (8 GB Mac = low-memory profile, ~15 min).
- Engine reused from vibe-coding-trap story look; added `vid` shot type (game footage window + caption band). Insights card "holds" = 30 s stills made from clancy_character_insights.MP4.
- Voice gotchas: Qwen says "Recon" -> "recount", "Recall" -> "recoil", names like "Dery Augol" garble; fixed by respelling in `voice.py` SAY and by writing "my teammate". small.en mis-hears too: confirm pronunciation with medium.en, and use digits ("stage 1", "2-0") in cue phrases.
- Facts on screen were read from the in-game cards, not guessed.

- v2 (same day, user feedback): no stats-card reading; each card cut to its real gameplay moment (gadget 1:52, Pumping Up Mortis reload 1:13); match at 1x with game sound ducked under voice (sfx.py game_stem); imgflip meme cards (`meme` extra); `cont` shots + section `min` keep the match continuous. Output `clancy-brawl-hockey-comeback-v2.mp4` 3:45. Render `--no-low-memory-mode -w 4` took ~10.5 min, min free RAM 28% = safe on this Mac.
- User prefers: no "I'm Nik" self-intro, natural lines, more real gameplay over card reading.

**Why:** user wanted 3-4 min proper long-form, ref style from a downloaded Brawl Stars video, commentary in own English voice.
**How to apply:** open items = user listen, thumbnail, upload (flag off synthetic, see [[synthetic-flag-off]]). Reuse make.py for the next gaming video; see [[no-parallel-ml-jobs]].
