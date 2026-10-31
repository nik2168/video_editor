# System Design, Animated: series plan

A playlist of animated system-design explainers on Code Nik. Every episode uses the same look and the same build pipeline. That means each video is cheaper to make than the one before, the series looks consistent, and the playlist doubles as a revision notebook.

- **Started:** 2026-10-04, after *Rate Limiter explained*
- **Owner:** @codenik
- **Next up (2026-10-19):** see [channel-plan.md](channel-plan.md). Short 16:9 "Clearly Explained" videos replace the hub-and-spoke bridge.

---

## 0. Bridge track (from 2026-10-07): superseded 2026-10-19 by [channel-plan.md](channel-plan.md)

**Why:** in the 28 days to 2026-10-04, Shorts got 2,193 views and long-form got 22.
- Claude Code Shorts pulled 1,246, 696, 274 and 207 views. System design Shorts pulled 174, 42 and 14.
- The system design long videos got 7 views (Rate Limiter) and 1 view (Caching).

The channel's audience is **Claude Code users**. A new channel's long videos are tested on that audience first, so classic "FAANG system design" long videos don't get picked up. The fix: keep this kit, look and professor tone, but point the topics at Claude/AI internals.

**Model: hub and spoke, one topic per week**
- Each week has 1 long **hub** (8–12 min, Claude Code topic) and 3–5 **spoke** Shorts on the same topic.
- Each Short gets two links to the hub:
  - the **Related video** field, set manually in Studio
  - the end card showing the hub thumbnail
- Each hub gets a pinned comment, an end screen to the next hub (or to the classic SD episode it bridges from), and the "Claude Code, Explained" playlist.
- **Format = mix:** a screen-recorded Claude Code demo (the `claude-code-mods-explained` pipeline: `cut.py`, camera wrapper, `assemble.py`) plus animated "under the hood" sections from `src/hyperframes/kits/system-design/`.
- **Hub arc:**
  1. the viewer's problem (result at frame 0)
  2. setup demo
  3. animated "what's actually happening"
  4. 2–3 real use-cases
  5. gotchas
  6. build your own
  7. recap + next video
- **Titles are search phrases:** "Claude Code X explained / tutorial / setup".

| # | Hub (long) | Slug | Bridges from | Spoke Shorts |
|---|---|---|---|---|
| B0 | **1000+ Hours of Claude Code, Explained in 9 Minutes** (how Claude Code works inside, pure animation, no screen recording) | `how-claude-code-works` | foundation for B1/B2/B4 (loop, context, cache, subagents, guardrails) | "Claude Code never touches your files" · "why long sessions get worse" · "3 things that silently reset the cache" |
| B1 | Claude Code Skills: complete guide + build your own | `claude-code-skills-explained` | the 696-view skills Short | top-5 recut · make a skill in 60 s · ponytail demo |
| B2 | Prompt caching explained: why Claude gets ~90% cheaper on repeat | `prompt-caching-explained` | Ep 2 Caching | cache-hit cost demo · "your bill doubled because…" |
|  | ↳ spoke shipped first: **"Never leave Claude Code idle for 1 hour"** (idle compaction + 1h cache TTL, 40× cold cost) | `claude-idle-cache-short` | rendered 2026-10-18, 0:55 | link it as Related video from B2 when B2 ships |
| B3 | Claude rate limits & 429s: how they work, how to never hit them | `claude-rate-limits-explained` | Ep 1 Rate Limiter | "why Claude says rate limited" · usage-limit tips |
| B3.5 | Claude Code builds an iPhone app and tests it in the iOS Simulator | `claude-code-ios-simulator` | Apple × AI lane (Alex Finn / Riley Brown angle) | "Claude watched my app run" · Simulator setup in 60 s |
| B4 | MCP explained: how Claude talks to tools (+ 5 servers to install) | `mcp-explained` | the MCP Short | one Short per MCP server · **100-second generic version `mcp-in-100-seconds` rendered 2026-10-15 (1:51, own voice, 16:9)** |
| B5 | Run AI locally on an 8 GB Mac: voice clone, TTS, LLMs | `local-ai-8gb-mac` | Apple × AI lane (Alex Ziskind angle), from our playground | "I cloned my voice on an 8 GB Mac" · one-model-at-a-time limit |
| B6 | I run my whole YouTube channel with Claude Code | `channel-with-claude-code` | case study (Duncan Rogoff angle) | HTML → MP4 · auto upload kit · insights tab |

**Interview Qs (from 2026-10-15):** standalone Shorts built from real system design interview questions, in Nikhil's own voice (`src/voices/nikhils-personal-voice`, Qwen clone). No long-form hub; each Short ends "follow for the next one". Same SD look and kit, badge `REAL INTERVIEW Q · NN`.

| Q | Question | Slug | Status |
|---|---|---|---|
| 1 | Bidding platform, 10-20k bidders on one product: partition by product, single writer (Kafka), Redis pub/sub + WebSocket fan-out | `bidding-system-short` | rendered 2026-10-15, 1:51 |

**Apple × AI lane:** Mac/iPhone content goes only where it overlaps AI/Claude, never generic "iOS tips". Fast Shorts cover one Apple × AI feature each, 1–2 days old (Stephen Robles' narrow-angle rule). Research and sources are in `docs/channel-research.md`.

**After B6:** hooks/mods deep dive, context window & `/compact`, subagents, "the Mac setup every Claude Code user should have".

**What to track weekly** (playground Insights tab):
- hub views from Shorts → related video
- hub average view duration ≥ 35%
- subs per 1k views

**Decision point ~2026-11-04:** if the hubs average at least 3× the old SD long-form views, keep the bridge. If not, rethink the topic or the format.

**Old SD long videos:** keep them up. Retitle them toward search with `make fill`, and end-screen into them from B2/B3.

---

## 1. Series bible

These rules are fixed for every episode.

| | |
|---|---|
| Playlist name | **System Design, Animated** (working name) |
| Language / voice | English. Brian (`src/voices/elevenlabs.wav`) through a Qwen3 Base clone, one take per section. Scripts spell numbers and headers the way they should be spoken. |
| Watermark | `@codenik` |
| Long-form | 16:9, **5–7 min**, 8–10 sections, YouTube chapters = sections |
| Shorts | **2 per episode**, 1080×1920, 1–2 min each. Each one ends on the long video's real thumbnail with a play button and "linked below". |
| Thumbnails | 4 landscape (long) + 4 vertical (Shorts) |
| Upload kit | `output/<slug>/<slug>.upload.txt`: title options, description, chapters, tags |

### Look (motion language)
- Near-black stage, a **single accent `#0A84FF`**, white and grey text.
- **Dot-matrix particle titles** that assemble and scatter.
- Dark UI cards (client, server, DB, cache…) joined by **dotted lines with moving blue request dots**.
- Corner-bracket frames, timelines, counters, and one physical metaphor object per concept (the rate limiter used a token bucket of white balls).
- The bed and SFX sit well under the voice.
- Copy the reference's motion language only, never its audio, wording or handle.

### Episode arc
This is the shape that worked for the rate limiter:

1. **Hook:** the interview question, plus a promise ("by the end you'll know X ways… and the answer interviewers want").
2. **Real problem:** one concrete, relatable scenario.
3. **The concept:** a one-line metaphor (the bouncer, the librarian, the check-in counter…).
4. **Naive version:** build the simplest thing.
5. **Where it breaks:** show the flaw visually, never just state it.
6. **Better approaches:** 2–3 of them, each with its trade-off.
7. **Going distributed:** many servers, races, failures.
8. **Interview answer + recap:** a checklist recap that works as a loop and payoff frame.

### Shorts formula
- **Short 1, core story:** the main idea told simply, start to finish (like `rate-limiter-core-short`).
- **Short 2, the deep twist:** one surprising failure mode or production detail (like `rate-limiter-redis-short`: race condition → Lua → Retry-After).

---

## 2. Production pipeline

Start every episode by copying `backup/rate-limiter-explained/video` into `src/hyperframes/videos/<slug>`.

1. **Script:** `input/<slug>/script.txt`, written as `## sN-name (~Ns)` blocks. Get it approved before any build.
2. **Voice:** `build/voice.py` (Qwen Base, cached per sentence group, re-rolls when the duration is off). It takes about 25 min per 5.5 min of speech on 8 GB. Only one MLX model can be loaded at a time.
3. **Word times:** `build/words.py` (whisper).
4. **Sections:** `build/src/sN-*.html`, using `RL.cues(WORDS)` phrase lookups so cues survive a regenerated voice.
5. **SFX:** `build/sfx.py`, with `<!--@SFX-->` cue lists mixed into one stem per section.
6. **Assemble and render:** `build/assemble.py` inlines `kit.{css,js}`, then render to `output/<slug>/`.
7. **Shorts:** copy the build into `<slug>-<angle>-short`, swap kit/assemble to portrait, and add the end card.

### Kit primitives

Existing primitives in `build/kit.js`:
- `Particles` (dot-matrix titles)
- `flights` (request dots on dotted paths)
- `bucket`
- `keys` (keyframe helper)
- `icons`
- `cues`

New primitives to build once and reuse:

| Primitive | First needed | Reused in |
|---|---|---|
| DB cylinder card (rows light up on read/write) | Ep 2 | 5, 8, 9, and every case study |
| Cache box with HIT (blue) / MISS (grey) flash, TTL ring | Ep 2 | 8, 10, AI semantic cache |
| Server rack card with load bar and health dot | Ep 3 | 4, 5, 7, case studies |
| Hash ring (servers + keys on a circle, arc ownership) | Ep 4 | 5, distributed cache |
| Replica fan-out (leader → followers, lag timer) | Ep 5 | 6 |
| Partition grid / shard tiles | Ep 5 | 7, 8 |
| Network-partition "cut" line | Ep 6 | 12, consensus |
| Queue lane with message pills + consumer cards | Ep 7 | 11, 12 |
| Padlock / lock token | later (distributed locks, ticket booking) | |

Done in Ep 2: the shared kit now lives in `src/hyperframes/kits/system-design/kit.{css,js}`, and each episode's `build/assemble.py` inlines it from there. Ep 2 added `RL.db`, `RL.cache`, `RL.ring`, `RL.lat`, `RL.anim`, `RL.typer`, `RL.boot` and `at.alt`. The rate limiter keeps its own copy. Since 2026-10-21 the kits are split into `system-design/` (base, every video), `story/` (edit + story renderers) and `shorts/` (portrait.css); see `src/hyperframes/kits/README.md`.

---

## 3. Roadmap: recommended order

> **Superseded 2026-10-21 by [system-design-syllabus.md](system-design-syllabus.md)**: the Core 31 order, backed by source frequency and including a GenAI track. The episode cards below are still valid as build notes.

Fundamentals come first. The later "Design X" episodes are **capstones** that reuse both the concepts and the animations from earlier episodes, so they're faster to build and the playlist reads like a course.

| # | Episode | What it covers | Builds on |
|---|---|---|---|
| 1 | **Rate Limiter** ✅ | fixed/sliding window, token/leaky bucket, Redis + Lua | — |
| 2 | **Caching** | cache-aside, write-through/back, TTL, LRU/LFU, stampede, invalidation | Redis from Ep 1 |
| 3 | **Load Balancing** | L4 vs L7, round robin / least-conn / IP hash, health checks, sticky sessions | `flights` reused directly |
| 4 | **Consistent Hashing** | mod-N reshuffle problem → ring → virtual nodes | Ep 3 (which server gets this key?) |
| 5 | **Database Scaling: Replication & Sharding** | leader-follower, read replicas, replica lag, shard keys, hot shards | Ep 4 ring |
| 6 | **CAP Theorem & Consistency** | partition demo, CP vs AP, strong vs eventual, quorum R + W > N | explains Ep 5 lag |
| 7 | **Message Queues & Kafka** | queue vs pub/sub, partitions, consumer groups, at-least-once, idempotency | |
| 8 | **Design a URL Shortener** 🎓 capstone | base62, key generation, cache, DB, 301 vs 302, analytics | Eps 2–5 |
| 9 | **SQL vs NoSQL & Indexing** | B-tree vs LSM tree, when to pick which | Ep 5 |
| 10 | **CDN & DNS** | "what happens when you type a URL", edge caching | Ep 2 |
| 11 | **Design a Notification System** 🎓 | fan-out, priority queues, retries, dedupe, rate limits | Eps 1, 7 |
| 12 | **Design WhatsApp** 🎓 | WebSockets vs polling, presence, ordering, delivery ticks | Eps 5, 7 |

### Backlog (unordered)

**Building blocks**
- API Gateway & service discovery
- Circuit breaker, retries & exponential backoff
- Idempotency keys
- Bloom filters
- Distributed locks
- Unique ID generation (Snowflake)
- Heartbeats & leader election (Raft, lite)
- Event sourcing & CQRS
- Saga vs two-phase commit
- Microservices vs monolith
- Blob / object storage (S3)
- Proxies (forward vs reverse)

**Case studies 🎓**
- News feed / Instagram: fan-out on write vs read
- YouTube / Netflix: chunking, transcoding, adaptive bitrate
- Uber / nearby friends: geohash, quadtree
- Typeahead / autocomplete: trie, top-k
- Google Drive / Dropbox: chunk dedupe, sync
- Web crawler: frontier, politeness, dedupe
- Payment system: idempotency, ledger, exactly-once illusion
- Ticket booking (BookMyShow): seat locking, holds with TTL
- Distributed cache (Redis internals)
- Leaderboard: sorted sets
- Pastebin / file sharing

**AI-era bonus** (fits the channel's Claude content; interviews increasingly ask these)
- LLM inference gateway: token-based rate limits, queueing, model fallbacks
- Vector search & RAG: embeddings, ANN index (HNSW)
- Semantic caching for LLM calls

---

## 4. Episode cards

### Ep 2: Caching
- **Slug:** `caching-v2` (`caching-explained` is the opencode test build and stays as it is)
- **Difficulty / interview frequency:** easy / very high
- **Hook:** "Your database is fast. Until a million people ask it the same question at once. Here's how every big app avoids that, and the three ways caching goes wrong."
- **Metaphor:** a librarian's **desk** (cache) vs the **stacks** in the basement (DB). Popular books stay on the desk.

| § | Section | ~s |
|---|---|---|
| s1 | Hook | 20 |
| s2 | Problem: product page, DB at 100% CPU, latency graph climbing | 35 |
| s3 | Cache-aside: miss → DB → store → hit. Timing badges ~1 ms vs ~50 ms | 50 |
| s4 | Write strategies: write-through vs write-back vs write-around, three lanes side by side | 50 |
| s5 | TTL & stale data: price changes, the cache still shows the old one | 35 |
| s6 | Eviction: memory is full → LRU vs LFU, books leaving the desk | 45 |
| s7 | Cache stampede: a hot key expires, 10k requests hit the DB → fix with lock / request coalescing / jittered TTL | 50 |
| s8 | Where caches live: browser → CDN → app → Redis → DB | 30 |
| s9 | Invalidation ("the hard problem") + interview checklist recap | 35 |

- **Short 1:** "Why the 2nd visit is 50× faster" (cache-aside, end to end).
- **Short 2:** "The bug that takes down big sites: cache stampede."
- **Kit:** reuse `Particles`, `flights`. New: DB cylinder, cache box (HIT/MISS), latency badge.
- **Interview answer:** cache-aside + TTL + LRU, a stampede guard, and say out loud what may be stale.

### Ep 3: Load Balancing
- **Slug:** `load-balancing-explained`
- **Difficulty / interview frequency:** easy / very high
- **Hook:** "One server can't handle your users. Ten servers can, but who decides which server gets each request?"
- **Metaphor:** **airport check-in counters** with a staff member pointing travellers to a counter.

| § | Section | ~s |
|---|---|---|
| s1 | Hook | 20 |
| s2 | Problem: one server, load bar red, vertical vs horizontal scaling | 35 |
| s3 | The load balancer: one front door, many servers | 35 |
| s4 | Round robin → weighted round robin | 40 |
| s5 | Least connections: one slow request hogs a server | 35 |
| s6 | IP hash & sticky sessions: shopping cart problem, plus why stateless servers are better | 45 |
| s7 | Health checks: a server dies, heartbeat stops, traffic reroutes | 35 |
| s8 | L4 vs L7: envelope vs reading the letter (path-based routing) | 40 |
| s9 | Who balances the balancer? Active-passive pair, DNS | 30 |
| s10 | Recap | 25 |

- **Short 1:** "How 1 website runs on 100 servers."
- **Short 2:** "Why your cart empties: sticky sessions."
- **Kit:** reuse `flights` heavily. New: server rack card with load bar + health dot.
- **Interview answer:** stateless app servers behind an L7 LB with least-conn + health checks, and a redundant LB pair.

### Ep 4: Consistent Hashing
- **Slug:** `consistent-hashing-explained`
- **Difficulty / interview frequency:** medium / high
- **Hook:** "Add one server to your cache, and suddenly almost every key is in the wrong place. Consistent hashing fixes that with a circle."
- **Metaphor:** a **clock face** with servers sitting on the hours, where each key walks clockwise to the next server.

| § | Section | ~s |
|---|---|---|
| s1 | Hook | 20 |
| s2 | Problem: `hash(key) % N`, 3 servers, keys neatly placed | 35 |
| s3 | Add server 4: `% 4`, ~75% of keys move, cache hit rate crashes | 40 |
| s4 | The ring: hash servers and keys onto 0…2³² | 45 |
| s5 | Add a node: only one arc moves | 35 |
| s6 | Remove a node: its keys slide to the neighbour | 30 |
| s7 | Uneven arcs → virtual nodes, each server appears many times | 45 |
| s8 | Where it's used: DynamoDB, Cassandra, CDNs, LB from Ep 3 | 30 |
| s9 | Recap | 25 |

- **Short 1:** "Why adding 1 server breaks your cache."
- **Short 2:** "Virtual nodes in 60 seconds."
- **Kit:** new hash ring primitive (the centrepiece of this episode).
- **Interview answer:** ring + virtual nodes, so only K/N keys move per node change. Mention replication to the next N nodes.

### Ep 5: Database Scaling: Replication & Sharding
- **Slug:** `database-scaling-explained`
- **Difficulty / interview frequency:** medium / very high
- **Hook:** "Your app went viral, and your database is the bottleneck. There are exactly two moves, copy it or split it, and each one comes with a trap."
- **Metaphor:** **photocopies of a notebook** (replicas) vs **tearing the notebook into A–M and N–Z** (shards).

| § | Section | ~s |
|---|---|---|
| s1 | Hook | 20 |
| s2 | Problem: one DB, reads 90% / writes 10% | 30 |
| s3 | Replication: leader takes writes, followers serve reads | 45 |
| s4 | Replica lag: post a comment, refresh, it's gone → read-your-writes | 45 |
| s5 | Failover: leader dies, a follower is promoted | 30 |
| s6 | Sharding: writes still too many → split data | 40 |
| s7 | Choosing a shard key: range vs hash, hot shard (celebrity user) | 50 |
| s8 | The cost: cross-shard joins, resharding (→ Ep 4 ring) | 35 |
| s9 | Recap: replicate for reads, shard for writes | 25 |

- **Short 1:** "Replication vs sharding in 90 seconds."
- **Short 2:** "Why your comment disappeared: replica lag."
- **Kit:** DB cylinder (from Ep 2). New: replica fan-out with lag timer, shard tiles.
- **Interview answer:** read replicas first, then shard by a high-cardinality key. Name the hot-key mitigation.

### Ep 6: CAP Theorem & Consistency
- **Slug:** `cap-theorem-explained`
- **Difficulty / interview frequency:** medium / high (often misunderstood, which is a good angle)
- **Hook:** "Most people explain CAP as pick two of three. That's wrong. Here's what it really says, using two bank branches and a cut phone line."
- **Metaphor:** **two bank branches** sharing a ledger by phone. The line gets cut.

| § | Section | ~s |
|---|---|---|
| s1 | Hook | 20 |
| s2 | Setup: two nodes in sync, a write replicates | 30 |
| s3 | Partition: the line is cut, and now a withdrawal arrives | 40 |
| s4 | Choose C: refuse the request (error), data stays correct | 35 |
| s5 | Choose A: accept it, the branches diverge, reconcile later | 35 |
| s6 | Why "pick 2" is wrong: P isn't optional. PACELC teaser (latency vs consistency when healthy) | 40 |
| s7 | Consistency levels: strong, eventual, read-your-writes | 40 |
| s8 | Quorums: N=3, W=2, R=2 → overlap guarantees a fresh read | 45 |
| s9 | Real systems: banks (CP), social likes (AP); recap | 30 |

- **Short 1:** "CAP theorem, the right way."
- **Short 2:** "Why your like count is wrong for a second."
- **Kit:** new partition cut line, vote/quorum chips.
- **Interview answer:** during a partition, choose per feature: payments CP, feeds AP. Tune with quorums.

### Ep 7: Message Queues & Kafka
- **Slug:** `message-queues-explained`
- **Difficulty / interview frequency:** medium / very high
- **Hook:** "When you place an order, the email, the invoice, and the warehouse don't happen in that request. They happen in a queue. Here's why that matters."
- **Metaphor:** a **restaurant ticket rail**: waiters pin orders, cooks take them at their own pace.

| § | Section | ~s |
|---|---|---|
| s1 | Hook | 20 |
| s2 | Problem: synchronous chain, the email service is slow, so checkout is slow; it's down, so checkout fails | 40 |
| s3 | The queue: producer → queue → consumer, decoupling + buffering a spike | 40 |
| s4 | Point-to-point vs pub/sub: one worker vs every subscriber | 40 |
| s5 | Kafka: a log, offsets, retention, replay | 45 |
| s6 | Partitions & consumer groups: parallelism, ordering per key | 45 |
| s7 | Delivery guarantees: at-most / at-least / "exactly once" → idempotent consumers | 45 |
| s8 | Dead-letter queue + back-pressure | 30 |
| s9 | Recap | 25 |

- **Short 1:** "Why big apps don't do everything at once."
- **Short 2:** "Charged twice? At-least-once delivery."
- **Kit:** new queue lane with message pills, consumer cards, offset pointer.
- **Interview answer:** async via a queue for non-critical work, partition by entity ID for ordering, idempotent consumers + DLQ.

### Ep 8: Design a URL Shortener 🎓 (capstone 1)
- **Slug:** `url-shortener-design`
- **Difficulty / interview frequency:** easy-medium / #1 most asked
- **Hook:** "Design TinyURL. It's the most asked system design question there is, and you already know every piece if you've watched this playlist."
- **Metaphor:** a **coat check**: hand over a long coat, get a tiny ticket back.

| § | Section | ~s |
|---|---|---|
| s1 | Hook + playlist callback | 20 |
| s2 | Requirements & numbers: 100M URLs/day, 10:1 read:write, 7-char codes | 45 |
| s3 | API: `POST /shorten`, `GET /:code` → 301 vs 302 (analytics trade-off) | 35 |
| s4 | Generating codes: hash + collisions vs counter + base62 | 50 |
| s5 | Key generation service: pre-generated keys, no collisions | 35 |
| s6 | Storage: key-value DB, sharded by code (→ Ep 5) | 35 |
| s7 | Read path: cache hot links (→ Ep 2), LB (→ Ep 3), CDN | 40 |
| s8 | Extras: expiry, custom aliases, abuse → rate limit (→ Ep 1), analytics via queue (→ Ep 7) | 40 |
| s9 | Full diagram assembles + interview checklist | 35 |

- **Short 1:** "How bit.ly turns a URL into 7 characters" (base62).
- **Short 2:** "301 vs 302: why bit.ly picks the slower one."
- **Kit:** almost entirely reused. This is the payoff of building blocks first.
- **Interview answer:** the full diagram, estimates first, and the 301/302 + KGS trade-offs called out.

### Short cards (Eps 9–12)

**Ep 9: SQL vs NoSQL & Indexing**
- **Hook:** "Postgres or MongoDB? Wrong question."
- **Metaphor:** a **book index** (B-tree) vs a **diary you only append to** (LSM tree).
- **Sections:**
  1. Hook
  2. Full table scan pain
  3. B-tree index
  4. Write cost of indexes
  5. LSM tree + compaction
  6. Relational vs document vs key-value vs wide-column
  7. When to pick which
  8. Recap

**Ep 10: CDN & DNS**
- **Hook:** "What happens when you type a URL and press enter, the animated version."
- **Metaphor:** **local branch libraries** of one central library.
- **Sections:**
  1. Hook
  2. DNS lookup chain (resolver → root → TLD → authoritative)
  3. TTL caching
  4. Origin far away = latency
  5. Edge caching
  6. Cache keys & purge
  7. Static vs dynamic
  8. Recap

**Ep 11: Design a Notification System 🎓**
- **Hook:** "One event, push, email, SMS, to 10 million users, without spamming anyone."
- **Metaphor:** a **post office sorting room**.
- **Sections:**
  1. Hook
  2. Requirements
  3. Event → queue fan-out per channel
  4. Templates & user preferences
  5. Retries & DLQ
  6. Dedupe / idempotency
  7. Rate limits per user (→ Ep 1)
  8. Full diagram

**Ep 12: Design WhatsApp 🎓**
- **Hook:** "How does a message know when to show one tick, two ticks, or blue ticks?"
- **Metaphor:** a **walkie-talkie line that stays open**.
- **Sections:**
  1. Hook
  2. Polling vs long-poll vs WebSocket
  3. Connection servers + session registry
  4. Offline storage & delivery
  5. Ordering per chat
  6. Ticks (sent/delivered/read)
  7. Groups fan-out
  8. Presence
  9. Full diagram

---

## 5. Tracker

`✅` done · `🟡` in progress · `—` not started

| # | Episode | Slug | Script | Voice | Build | Render | Thumbs | Shorts (2) | Uploaded | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Rate Limiter | `rate-limiter-explained` | ✅ | ✅ | ✅ | ✅ 5:40 | ✅ 4+4 | ✅ core 1:43 · redis 1:08 | | |
| 2 | Caching | `caching-v2` | ✅ v2 | ✅ | ✅ | ✅ 8:09 | ✅ 3 | 🟡 core 1:39 (`caching-core-short`, no music) · stampede — | — | Real episode, started 2026-10-05: script `input/caching-v2/script.txt` (11 sections, ~8 min, professor tone). `caching-explained` is the opencode agents' test build and stays as it is. |
| 3 | Load Balancing | `load-balancing-explained` | — | — | — | — | — | — | — | ⏸ paused 2026-10-07 (bridge track first, §0) |
| 4 | Consistent Hashing | `consistent-hashing-explained` | — | — | — | — | — | — | — | |
| 5 | DB Replication & Sharding | `database-scaling-explained` | — | — | — | — | — | — | — | |
| 6 | CAP & Consistency | `cap-theorem-explained` | — | — | — | — | — | — | — | |
| 7 | Message Queues & Kafka | `message-queues-explained` | — | — | — | — | — | — | — | |
| 8 | Design a URL Shortener | `url-shortener-design` | — | — | — | — | — | — | — | capstone |
| 9 | SQL vs NoSQL & Indexing | `sql-vs-nosql-explained` | — | — | — | — | — | — | — | |
| 10 | CDN & DNS | `cdn-dns-explained` | — | — | — | — | — | — | — | |
| 11 | Design a Notification System | `notification-system-design` | — | — | — | — | — | — | — | capstone |
| 12 | Design WhatsApp | `whatsapp-design` | — | — | — | — | — | — | — | capstone |

**Per-episode checklist:**
1. Script v1
2. User approval
3. Voice
4. Look preview (first 3–4 sections)
5. Full build
6. SFX/music
7. Render
8. Thumbnails
9. Upload kit with chapters
10. Short scripts
11. Shorts build
12. Shorts thumbnails
13. Upload (`make upload`, see §6) + Studio checklist

---

## 6. Publishing

Uploads are semi-automatic: the tool types everything in, and you still review each video and press publish. Use the playground's **Uploads** tab (`make playground` → Uploads); its **Insights** section shows each episode's retention marked with its sections, so the weak spots inform the next script. Setup and CLI details are in `src/tools/youtube-upload/README.md`.

1. **Long video:** `make upload SLUG=<slug>`. It goes up private, with title option 1, the description and chapters, tags, `thumbnail-1`, the playlist, and the synthetic-voice flag.
2. **Shorts:** `make upload SLUG=<slug>-...-short LONG=<slug> PUBLISH_AT=<date>`. The long video's link is filled in automatically, and the Short is scheduled.
3. **In Studio, for each video:**
   - Thumbnail → Test & compare (long video)
   - Shorts → Related video
   - end screen
   - watch it once
   - publish
4. **Once public:** `make comment SLUG=<slug>`, then pin the comment in Studio.

**Release cadence:**
- The long video goes out first.
- Short 1 follows 1–2 days later, and Short 2 2–3 days after that, using `PUBLISH_AT` so they drip out.
- Aim for about one episode every 1–2 weeks: a human pace, with no bulk uploads.

**Channel safety:** the upload method doesn't matter to YouTube. What matters is avoiding "inauthentic content" (mass-produced, templated videos with little human input). Keep hooks, metaphors and thumbnails different in every episode, keep approving scripts by hand, and leave the synthetic-voice disclosure on.

**Gate:** API uploads stay locked to private until YouTube approves the API project's audit (see the README). Until then, use `DRY=1` to check the kit and upload by hand.

---

## 7. Research sources (2026)

- [Educative: System Design Interview Questions 2026](https://www.educative.io/blog/system-design-interview-questions)
- [LeetCode Discuss: Most Asked System Design Interview Questions for 2026](https://leetcode.com/discuss/post/7494779/most-asked-system-design-interview-quest-v1ie/)
- [techinterview.net: Google System Design Interview, 10 Real Questions (2026)](https://www.techinterview.net/blog/google-system-design-interview-questions-2026)
- [Gitgood: Top 30 System Design Interview Questions 2026](https://gitgood.dev/blog/top-30-system-design-interview-questions-2026)
- [DesignGurus: System Design Fundamentals, 25 Core Concepts](https://www.designgurus.io/blog/system-design-interview-fundamentals)
- [DesignGurus: System Design for Beginners Roadmap](https://www.designgurus.io/blog/system-design-for-beginners)
- [systemcraft.in: CAP, Caching, Sharding concepts](https://systemcraft.in/concepts/)

What the research showed:
- **Most asked:** URL shortener, rate limiter and notification system come up most often.
- **Medium tier:** chat, feed, proximity, typeahead and video streaming dominate.
- **New in 2026:** loops increasingly add an AI-serving angle, such as an LLM gateway or vector search.
- **Where beginners start:** fundamentals roadmaps begin with load balancing, caching, databases, consistent hashing and CAP.
