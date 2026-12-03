---
name: weight-space-60s-short
description: 2026-11-05 ref-style Short on MIT Weight-Space Programming; dark/paper blur-morph look with Figma selection-box captions; Puck 1.06; not uploaded
metadata:
  type: project
---

2026-11-05: user asked for a new Short with the "same style, script and visuals" as a @princegupta.ai reel, same topic (MIT CSAIL "Sparks of Weight-Space Programming"), CTA = pinned comment link (YouTube has no DMs). Project `src/hyperframes/videos/weight-space-60s`, script `input/weight-space-60s/script.md`, output `output/weight-space-60s/`. Not uploaded.

**Look (reusable template):** near-black grid bg, warm paper act, only 2 hard cuts, everything else blur-morph; word-synced top captions in Inter + italic Instrument Serif with Figma selection boxes; one canvas prop per idea. All in build/kit.css + build/src/s1.html; LINES markup (^bold _italic_ [selection] !big) must match whisper tokens 1:1 (asserted).

**Why fact-check matters:** the ref called it a paper and implied new ability; the primary post is a blog post, the gain is loop removal, and Gemma 3 270M failed. Always read the primary source when remaking someone's news Short.

**Gotchas:** words.py --model writes s1-words.medium.en.json, assembler reads s1-words.json (copy it). Kokoro: "A.I." splits the sentence (use raw AI), Qwen = "Q-wen" (respell Kwen), 517 -> "five seventeen". Python re.sub replacement strings turn \b into backspace: slice-replace instead. Whisper hears "scored 25" as "scoring 5" in the long pass though the audio is right; check by transcribing the span alone. For highlights on real pages, read rects from a DOM Range and capture at a narrow viewport so text reflows bigger.

Related: [[shorts-safe-zone]], [[kokoro-onnx-voices]], [[real-page-captures]], [[rate-limiter-60s-short]]

**v2 (2026-11-05, same day):** user rejected my v1 script ("not natural, hard to understand, missing the flow") and asked for their own voice, the ref's exact script and visuals, and the ref's music. `weight-space-60s-v2`, 47.8 s. nikhils-personal-voice via Qwen 1.7B-8bit with one take per sentence (GROUP 1, GAP 0.3, ATEMPO 1.0; ATEMPO 1.1 + grouped takes ran 41 s and blurred words). Respell: LLM = "el el em", Qwen = "Kwenn"; do say() after sentence split so "M.I.T. research" doesn't end a sentence. Music mixed outside HyperFrames by build/master.sh (main + no-music copy, BED_DB -13). Ref bed = Luke Muzzic remix of Soap&Skin "Me and the Devil" found with `uv run --with shazamio` on the L-R side channel (voice cancels, bed stays): reuse this to identify any ref music. Don't claim a ref has no music from loudness alone.

**v2 fixes (same day):** "el el em" sounded like three separate letters: raw `LLM` reads as one word (user's complaint). Music: the song's opening is sparse piano notes, continuous sound jumps at 6.14 s, so bed starts at -ss 6.12 to hit frame 0; user wants music audible from frame 1, measure the bed's real onset, not just the first note. Bed -16 dB + EQ carve at 1.5k/3k in build/master.sh.

**v3 (2026-11-06):** user pointed at `output/voice-tests/mark-sizes/1.7B-take07-like.wav` and asked for that voice + "bg music 20% louder". That file is a 7 s test sample, not a VO — its recipe lives in the prior session's `sizes.py`: reference `src/assets/voices/voice_preview_mark---casual-relaxed-and-light` (ElevenLabs "Mark - casual, relaxed and light" preview, 6.35 s), Qwen3-TTS 1.7B-Base-8bit, top_k 50, rep 1.5. When a user picks a voice "take", find the generating script and re-synthesize — don't try to reuse the sample. Asked and they chose the take10 sampling (temp 0.9 / top_p 0.9, the slower of the two) to stay near the v2 length, and read "+20%" as +20% of the dB number: BED_DB -16 -> -12.8 (bed measures 3.4 dB hotter vs program than v2). `weight-space-60s-v3`, 45.9 s, -14.1 LUFS, rendered, not uploaded; thumbnail + upload kit reused from v2.

**Re-voicing this project = reconciling four cue lists** against the new whisper transcript, since all timing derives from it: `build/src/s1.html` cue block + the LINES caption array (1:1 token assert), `build/sfx.py` at() phrases, `build/srt.py` SEQFIX/TOKFIX (TOKFIX is the one that changes token count; SEQFIX must be same-length). The Mark take needed only two: "Weightspace" became "Weight Space" (cue + caption split) and "coin" became "Quen". Also: a fresh project copy has no `.hyperframes/render-outputs.json`, so the render lands as `<slug>_<date>.mp4` and must be renamed to `<slug>.mp4` for master.sh, and `cp -R` drops master.sh's exec bit.
