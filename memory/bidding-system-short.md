---
name: bidding-system-short
description: 2026-10-15 Interview Q1 Short "20,000 bids on 1 product" (1:51), user's own Qwen voice, SD style; kick-off of a real-interview-questions Short series
metadata:
  type: project
---

Slug `bidding-system-short` (src/hyperframes/videos/, input/, output/, src/hyperframes/thumbnails/). The user was asked in a real interview to design a bidding platform with 10-20k bidders on one product. Built by Sonnet 5.5 from an Opus plan (`~/.claude/plans/so-recently-i-had-delightful-brooks.md`), cloned from the caching-core-short template.

**Story/script:** hook "real interview" → race condition (lost update) → row lock melts the DB → one owner per product (stock-exchange matching engine, LMAX 6M orders/s, Fowler 2011) → API → Kafka keyed by product → single consumer holds top bid in memory → Redis pub/sub + WebSockets, latest price ~10×/s → crash = replay the log → "follow for the next one". Rate limit + bid_id idempotency are silent chips only. Script v2 is natural full sentences (see [[natural-spoken-scripts]]).

**Voice:** `src/voices/nikhils-personal-voice` via Qwen3 Base in `build/voice.py` (temp 0.9, top_k 50, rep 1.5, re-roll guard); s1 take was 55 s, 0 re-rolls. Polish each section with `src/tools/voice-clean.sh --no-tighten --studio`, then `assemble.py --words`. Whisper mishears "race condition" as "raised condition", "bid" as "bit", "Short" as "show": give cues alt spellings. Numbers come back as digits.

**Output:** `output/bidding-system-short/bidding-system-short.mp4` (1080x1920, 111.4 s, -13.9 LUFS), thumbnail-1-bids.png, .upload.txt. Loop: last frame = frame 0. Not uploaded yet.

**How to apply (Interview Q2+):** copy this project; keep the badge `REAL INTERVIEW Q · NN`, same kit, camera-follow pattern from s5 (fade nodes that leave the camera or they slide under the watermark/badge). Series tracker is in `docs/system-design-series.md` ("Interview Qs"). See [[system-design-series]] and [[voice-tts-tooling]].
