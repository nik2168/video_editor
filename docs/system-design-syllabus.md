# System Design syllabus (HLD + GenAI)

This is the source of truth for **what** the System Design, Animated series covers and **in what order**. How each episode is made lives in [system-design-series.md](system-design-series.md).

- **Built:** 2026-10-21
- **Rule:** a topic is in the Core set only if at least 2 independent sources list it.
- **Scope:** HLD only. LLD (OOP, SOLID, patterns, parking lot…) is a separate future playlist, about 22 videos.

## Sources

No company publishes an official syllabus, so "most asked" means **sources agree**.

| Key | Source | What it gives us |
|---|---|---|
| **P** | [PracHub top 30](https://prachub.com/resources/top-30-system-design-questions-ranked-by-how-often-they-re-asked) (Jul 2026) | Frequency: mentions across 11 question banks (Hello Interview, IGotAnOffer, Exponent, Alex Xu, Tech Interview Handbook…). Shown as `P n/11`. |
| **DG** | [DesignGurus Google/Meta/Amazon top 15](https://www.designgurus.io/blog/system-design-interviews-at-google-meta-amazon) | Ranked list + per-company round format |
| **HI** | [Hello Interview, System Design in a Hurry](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction) | Modern concept / technology / pattern list + 32 problem breakdowns by ex-FAANG interviewers |
| **EX** | [Exponent 2026 guide](https://www.aced.io/blog/system-design-interview-guide) + [AI-engineer guide](https://www.aced.io/blog/ai-engineer-interview-questions) | Company-tagged questions; AI/LLM infra is now category #1 |
| **XU** | Alex Xu, *System Design Interview* Vol 1 + 2 | The standard worked-problem set |
| **GX** | Aminian & Sheng, [*GenAI System Design Interview*](https://blog.bytebytego.com/p/our-new-book-generative-ai-system) (ByteByteGo) | GenAI case studies (ChatGPT chatbot, RAG, Smart Compose…) |
| **AG** | [ombharatiya/ai-system-design-guide](https://github.com/ombharatiya/ai-system-design-guide) (refreshed Oct 2026) | AI interview reports through Sep 2026: RAG, agents, voice |
| **PR** | [donnemartin/system-design-primer](https://github.com/donnemartin/system-design-primer) | Broad concept index. Content is from 2017–19, so use it as a base only. |
| **DDIA** | Kleppmann & Riccomini, *Designing Data-Intensive Applications* 2e (2026) | Depth check for every fact we put on screen |
| **YT** | [Playlist audit](system-design-playlist-audit.md) (2026-10-21) | How 11 YouTube playlists cover the Core set: saturated topics vs open ones (Typeahead, Notifications, GenAI #27–31) |

**How interviews run** (DG):
- **Google:** 45–60 min. One round for junior/mid, up to three for senior. Product-shaped questions (YouTube, Maps, Drive).
- **Meta:** about 45 min. E4/E5 get one round, E6+ get two. News Feed is very common.
- **Amazon:** 1–2 rounds. Expect to tie design choices to the Leadership Principles.

---

## Core set: 31 episodes (film in this order)

Concepts come first, and each problem uses only concepts already taught.

| # | Episode | Type | Evidence | Must say in the interview | Status |
|---|---|---|---|---|---|
| 1 | Rate Limiter | problem | P 9/11 · DG #8 · HI · XU | token/sliding window, Redis + Lua, 429 + Retry-After | ✅ rate-limiter-explained |
| 2 | Caching | concept | HI · PR · DDIA | cache-aside, TTL, LRU, stampede guard | ✅ caching-v2 |
| 3 | The interview framework + estimation | concept | HI · PR · XU | requirements → numbers → API → data model → HLD → deep dives; QPS/storage math | todo |
| 4 | **Design a URL Shortener** | problem | **P 11/11** · DG #1 · HI · XU | base62 vs KGS, 301 vs 302, cache hot links | todo |
| 5 | Databases: SQL vs NoSQL + indexing | concept | HI · PR · DDIA | B-tree vs LSM, pick by access pattern | todo |
| 6 | Replication + sharding | concept | HI · PR · DDIA | read replicas, lag, shard key, hot keys | todo |
| 7 | **Design a News Feed** (Twitter/Instagram) | problem | P 10/11 · DG #2, #5 · HI · XU | fan-out on write vs read, celebrity hybrid | todo |
| 8 | API design + real-time (polling, WebSocket, SSE) | concept | HI · PR | REST/gRPC, pagination, push channels | todo |
| 9 | **Design WhatsApp** (chat) | problem | P 10/11 · DG #3 · HI · XU | WebSocket gateways, ordering, delivery ticks, presence | todo |
| 10 | Blob storage + CDN | concept | HI ("large blobs") · PR | presigned URLs, chunking, edge cache | todo |
| 11 | **Design YouTube / Netflix** | problem | P 10/11 · DG #4 · HI · XU | transcoding pipeline, adaptive bitrate, CDN | todo |
| 12 | **Design Dropbox / Google Drive** | problem | P 8/11 · DG #9 · HI · XU | chunk dedupe, metadata DB, sync conflicts | todo |
| 13 | **Design Typeahead / Autocomplete** | problem | P 9/11 · DG #10 · XU | trie + top-k per prefix, precompute, cache | todo |
| 14 | Message queues + Kafka | concept | HI · PR · DDIA | partitions, consumer groups, at-least-once + idempotent consumers, DLQ | todo |
| 15 | **Design a Notification System** | problem | P 7/11 · DG #14 · HI · XU | fan-out via queues, priority, retries, dedupe | todo |
| 16 | **Design a Web Crawler** | problem | P 8/11 · DG #7 · HI · XU | URL frontier, politeness, dedupe (Bloom filter) | todo |
| 17 | Consistent hashing | concept | HI · PR · XU · DDIA | ring + virtual nodes, K/N keys move | todo |
| 18 | **Design a Distributed Cache / KV store** | problem | P 6/11 · DG #12 · HI · XU | consistent hashing, replication, eviction, hot keys | todo |
| 19 | CAP + consistency models | concept | HI · PR · DDIA | partition → choose per feature, quorums R + W > N | todo |
| 20 | Geo indexing (geohash, quadtree) | concept | HI · XU | proximity search without a full scan | todo |
| 21 | **Design Uber** (+ Yelp proximity) | problem | P 9/11 + 7/11 · DG #11 · HI · XU | location updates, geo index, matching | todo |
| 22 | Contention: idempotency, locks, transactions, sagas | concept | HI ("contention", "multi-step") · DDIA | idempotency keys, distributed lock with TTL, saga vs 2PC | todo |
| 23 | **Design Ticketmaster** (BookMyShow) | problem | P 6/11 · DG #13 · HI | seat hold with TTL, virtual waiting room | todo |
| 24 | **Design a Payment System** | problem | P 6/11 · HI · XU | idempotency, ledger, reconciliation, exactly-once illusion | todo |
| 25 | **Design Google Docs** | problem | P 6/11 · DG #6 · HI · EX | OT vs CRDT, WebSocket sessions | todo |
| 26 | **Design ChatGPT** (LLM serving) | GenAI | P 3/11 · HI · GX ch4 · EX (Google, OpenAI) | streaming, KV cache, continuous batching, token rate limits | todo |
| 27 | **Design batch inference on a GPU cluster** | GenAI | EX (Anthropic ×3) · AG | dynamic batching, queueing, latency vs throughput, backpressure | todo |
| 28 | **Design an LLM gateway** | GenAI | EX (3rd-party LLM: rate limits, fallback) · AG | model routing, fallbacks, semantic cache, cost budgets | todo |
| 29 | **Design a RAG system** | GenAI | GX ch6 · EX (Scale AI, Databricks, Sierra) · AG | chunking, embeddings, vector DB (HNSW), multi-tenant isolation, eval | todo |
| 30 | **Design an AI agent** (customer support) | GenAI | EX (Sierra ×4, Anthropic, safeguards) · AG | tool loop, guardrails, human approval, step budget, debugging | todo |
| 31 | **Design a real-time voice agent** | GenAI | EX (voice AI app) · AG ch18 | STT → LLM → TTS streaming, latency budget, barge-in, WebRTC | todo |

**Remaining:** 29 episodes. At 1 per week that's about 7 months, at 2 per week about 3.5 months.

## Long tail (after the Core set)

These are asked less often, or by only one source.

- **Problems:**
  - Job scheduler (P 5, DG #15)
  - Ad click aggregator (P 5)
  - Metrics/monitoring (P 5)
  - Google Maps (P 5)
  - Message queue design (P 4)
  - Food delivery (P 4)
  - Stock exchange (P 4)
  - Hotel booking (P 3)
  - Top-K / leaderboard (P 3, HI)
  - Unique ID generator (P 3)
  - S3 object storage
  - Tinder (P 2)
  - FB Live Comments (HI)
  - Online auction, which also covers our bidding Short (HI)
  - Flash sale (HI)
- **Concepts:**
  - Load balancing
  - API gateway + service discovery
  - Search index (Elasticsearch)
  - Consensus / leader election (Raft)
  - Bloom filter + HyperLogLog
  - Stream processing (Flink)
  - Long-running tasks / workflows (Temporal)
  - Circuit breaker + retries
  - Event sourcing / CQRS
- **GenAI:**
  - Model-weight distribution (EX)
  - Training cluster (EX, Robinhood)
  - Document ingestion pipeline (EX, Databricks)
  - Multimodal file upload into model context (EX, xAI)
  - Text-to-image / video (GX)
