---
name: system-design-series
description: "Ep 2 caching-v2 rendered 2026-10-05; 2026-10-04 plan to turn the rate-limiter video into a \"System Design, Animated\" playlist; roadmap + tracker live in docs/system-design-series.md; next = Caching"
metadata:
  node_type: memory
  type: project
  originSessionId: b735d712-a13a-456d-86de-d529198a53bc
  modified: 2026-10-07T17:08:46.856Z
---

On 2026-10-04 the user decided to turn the rate limiter video into a whole System Design playlist, with every episode in the same theme. The goals are to help them revise, to teach viewers through animation, and to make each video faster to build.

The plan, roadmap, episode cards and status tracker are in `docs/system-design-series.md`. Keep its tracker table updated as episodes progress.

Recommended order (building blocks first, then "Design X" capstones that reuse the visuals):
1. Rate Limiter ✅
2. Caching
3. Load Balancing
4. Consistent Hashing
5. DB Replication & Sharding
6. CAP
7. Message Queues/Kafka
8. URL Shortener (capstone)
9. SQL vs NoSQL
10. CDN & DNS
11. Notification System
12. WhatsApp

**Why:** a consistent theme plus a reused pipeline makes the series cheap to produce, and the user is also using it to revise.

**How to apply:** each episode is a 16:9 long-form (5–7 min) plus 2 Shorts, built by copying the [[rate-limiter-longform]] project and pipeline. Get the script approved first. Add new kit primitives (DB cylinder, cache box, hash ring, queue lane…) once and reuse them. The doc suggests promoting the kit to a shared `src/hyperframes/kits/system-design/`.

**Ep 2 status (2026-10-05):**
- Caching was built as `caching-v2`: 8:09, 11 sections, rendered to `output/caching-v2/`, with 3 landscape thumbnails and an upload kit.
- `caching-explained` is the user's opencode-agents test build. Leave it alone.
- The shared kit now lives in `src/hyperframes/kits/system-design/`.
- In `voice.py`, a SAY map fixes TTS spellings. Plural "TTLs" is mispronounced, so it is spoken as "T T L values".
- Short 1 is `caching-core-short`: 1:39, rendered 2026-10-05.
  - It opens on the Facebook-outage hook, which the user picked over a "50× faster" hook.
  - It has **no background music**. The user asked for none in the Short.
  - The kit is now size-aware: a Short sets `window.RL_SIZE` and adds `portrait.css`.
  - Qwen says "Caching" as "catching", so the SAY map spells it "Cashing".
- Next: Short 2 (the stampede), then Ep 3, Load Balancing.

**2026-10-07 pivot:** the classic track is paused. The long videos got 7 views and 1 view, while the Claude Shorts got 1,000+.
- The series continues as a **bridge track** that applies the same kit to Claude/AI internals: B1 Skills, B2 Prompt caching, B3 Claude rate limits, B4 MCP.
- See [[channel-strategy]] and §0 of `docs/system-design-series.md`.

**2026-10-21 syllabus:** the order is now `docs/system-design-syllabus.md`, a **Core 31** list where every item is backed by at least 2 sources (PracHub 11-list frequency, DesignGurus, Hello Interview, Exponent, Alex Xu, the ByteByteGo GenAI book). It runs concepts → problems and ends with 6 GenAI designs (ChatGPT serving, batch inference, LLM gateway, RAG, agent, voice agent). Ep 1 and Ep 2 are done; next is #3 framework + estimation, then #4 URL shortener. The system-design-primer repo only receives link fixes (content from 2017–19), so it's a base, not the truth. LLD is a separate future playlist.

**2026-10-21 motion layer:** `docs/sd-motion-playbook.md` maps each episode beat to a motion move. The kit now has `RL.camera` (moves `.rl-world`), `A.snap`/`A.strike`, `RL.glassChart` and `RL.matchCut`; a test render was made, awaiting user approval. More moves to port are in JagZ999/explainer-video's PLATTER.md (MIT).

**2026-10-21 kit split:** `src/hyperframes/kits/` now has `system-design/` (base, loaded by every video), `story/` (edit.js v2 + story.js) and `shorts/` (portrait.css). The per-video `build/edit.*` and `story.*` copies were removed. The table is in `kits/README.md`. Fix kit code there, never in a video's build/.

**2026-10-21 competitor audit:** `docs/system-design-playlist-audit.md` compares 11 YouTube playlists against the Core 31. No single playlist covers more than 68% (Hello Interview, Exponent); all of them together cover 84%. Concepts are saturated (about 8 of 9 channels cover each). Open topics: Typeahead (PracHub 9/11), Notifications, Payments, Google Docs, and all of GenAI #27–31. The user hasn't decided whether to reorder episodes.

**2026-10-21 playlists + SEO (live):** two public playlists were created by `make series` (src/tools/youtube-upload/series.py + series/system-design.json):
- **Course** PLUTTZ-SjJla0: Ep 1 GpJKmgBKgkw, Ep 2 4bgcjM6vm7A
- **Shorts** PLck6K2O5DTB8: 5-DgU1400IM, ruTBjXDgtyM, W3gPY102WFE, HqzV5esk8Jc

Titles are keyword-first and end in "| System Design Ep N" (long-form) or "| System Design" / "| System Design Interview" (Shorts). Every description has a "📚 System Design series" block with both playlist links and every episode's link.

**How to apply:** for each new System Design upload, add it to the json (long-form gets `ep` + `label`), then run `make series APPLY=1`. The run is idempotent: it replaces the block, adds or moves playlist items and never deletes. Pick titles only through the json, because the script overwrites them. Studio-only steps remain manual: each Short's Related video and the end screens.
