---
name: zuck-race-10s-short
description: 2026-11-12 Zuckerberg "secret master plan" video in the elon_short.mp4 3D toy-diorama style; v1 125.8 s + v2 124.0 s (Opus-refined script, globe + hiring scenes) rendered, awaiting user verdict
metadata:
  type: project
---
User asked (11-12) for ref_video/elon_short.mp4 (170 s: "you're X, losing the AI race... secret master plan, each company feeds the AI") remade for Mark Zuckerberg, Mark clone voice, same look. Then: "complete it, minimal soft sfx, the OpenAI whoosh at 0:06 is too harsh".

Project `src/hyperframes/videos/zuck-race-10s`; outputs `output/zuck-race-10s/zuck-race-10s.mp4` (10 s v1) and `zuck-race-full.mp4` (125.8 s, 1080x1920, -14.5 LUFS, render 2.5 min with `--browser-gpu -w 2`).
Script (build/script-full.txt): hook, turn, people (MSL, Scale AI $14.3B/49%, $100M packages), compute (Prometheus 1 GW, Hyperion 5 GW, ~$140B capex), power (6.6 GW nuclear Vistra/Oklo/TerraPower), data (3B people, Meta AI in search bars), glasses (7M Ray-Ban Meta 2025), callback ($80B Reality Labs = glasses hardware), Neural Band, close ("Like, literally."). Honest ending: only the model is missing (Muse status unverified).
Pipeline: build/voice.py (one sentence per Qwen take, GAPS per sentence, cached parts) -> timing.py (whisper per take) -> beats.py (assets/beats.json) -> captions.py + index.py -> audio.py (soft SFX, lowpass 4.5 kHz, ~41 cues) -> render. scene.js = hook sets; acts.js = acts 2-10, one set per section keyed to sentence/word times (wt(sentence, word); whisper spells numbers "$14", "80", "7").
Gotchas: three.js `position`/`rotation` are read-only so no Object.assign with them; box() defaults castShadow=true; additive spot cones wash out the frame; crowd inside camera = giant heads; sed -i needs '' on macOS; sheet.py = stills contact sheet.
Harsh SFX replaced: old 5.95 whoosh 7150994d and 6.35 whoosh 7843f159 (-4 dB) removed; library picks by spectral centroid (soft: edf585a5, 99eb6767, pop 0f2793da, thump 47aa1d50/bd05aa9c).
Weak spots: grey-blob bodies, wristband hand small, no voice listen yet. AI disclosure needed in description. Photos credited in assets/img/CREDITS.md (Wang CC BY-SA, Meta Platforms).
Related: [[armor-bullets-short]], [[explainatory-motion-skill]], [[ai-voice-disclosure]]

**v2 (11-12, same day):** user said v1 was ~50% of what they wanted ("make it 99%") and asked for an Opus (medium effort) script refinement + Haiku helper: you ARE Mark; lab needs data -> world globe with Facebook/Instagram/WhatsApp user dots + ticking UI; then hire OpenAI's top researchers with big packages; extra engagement hooks. Output `output/zuck-race-10s/zuck-race-v2.mp4` (124.0 s, -14.6 LUFS). Script in build/script-v2.txt (+ notes), v1 backups in build/v1/.
Fact checks (Haiku): Family DAP 3.64B Q3 2026 (counter target); Zhao "helped build ChatGPT" (not "creator"); Altman's $100M claim disputed by Meta CTO so wording = "reported at a hundred million dollars or more"; Muse Spark (Apr 2026) is competitive, not dominant, so the close says "only piece left to prove is the model".
New: globe (earth-toy.png/earth-dots.json from three.js example specular map), DOM #ui card + #steps tracker driven from scene.js applyUi, hiring set (money-bag carriers), plug gag, WASTED -> HARDWARE LAB signs. captions.py merges clipped last words. Subagent tips: Opus wrote script-v2 in ~2 min; Haiku did web fact-check in 40 s.
Weak: researchers/hire shots small, wrist hand small, still not listened.

**v3 (11-12, same day):** user notes on v2: remove "80B might be your smartest bet" + the whole callback section (it made no sense), replace with how rich you are (ref: "world's first trillionaire"); open with "You're Mark Zuckerberg"; mention Muse at the end ("your agent will be used by millions"), show a cutaway office building where people hand work to a Meta robot (their ref screenshot of Grok Bot floors); data centres from an aerial dusk view like their TerraFAB screenshot; end: you know which products/places, unlimited ad revenue, "control of most of humanity".
Output `output/zuck-race-10s/zuck-race-v3.mp4` (117.1 s, -14.6 LUFS). Script build/script-v3.txt (31 sentences); voice takes remapped by text from v2 (only 5 new takes, ~1 min). Hook = "You're Mark Zuckerberg, worth over two hundred billion dollars" (Forbes $242B / Bloomberg $218-256B Oct 2026). Close: Muse cube snaps into the "?" slot, agent building + 10,000,000+ Muse accounts card (Q3 call), ad globe with bags/pins + $200B+/yr, 2,200 pocket phones, "Like, literally."
Code: hook timings come from words (HK in scene.js); acts.js maps v2 sentence numbers via mapIdx; build/patch_v3.py is the one-shot patch; v2 sources in build/acts-v2.js + build/v1.
Weak: researchers/hire shots small, hall + wrist small, ad globe small, never listened.

**Upload kit (11-12):** output/zuck-race/ = zuck-race.mp4 (copy of v3), zuck-race.upload.txt (5 titles, rec. "Zuckerberg's secret plan to win AI"; description with sourced facts, AI disclosure, CC BY credits), thumbnail-1.png ("ZUCK'S SECRET AI PLAN" over cash pyramid + face) and thumbnail-2.png ("$200B AND STILL LOSING?" over globe). Thumbnail source src/hyperframes/thumbnails/zuck-race/ (shot.cjs, W=1080 H=1920). Kit parses clean with yt.parse_kit. Playground slug = zuck-race. Not uploaded.
