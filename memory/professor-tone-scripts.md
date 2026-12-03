---
name: professor-tone-scripts
description: "Long-form explainer scripts must sound like a professor building intuition (one running real-world story, deep concepts), not a basic tutorial; ~8 min OK"
metadata:
  node_type: memory
  type: feedback
  originSessionId: aaa71300-d158-4d34-8852-6998c78ec667
  modified: 2026-10-05T03:00:02.519Z
---

On 2026-10-05 the user rejected caching script v1 ("feels like a basic tutorial"). They asked for it to "feel like a human is explaining things, like a stanford professor", to "build up natural understanding with real world example that they able to connect with database concepts", and to cover "every deep aspect", not just the basics. Up to 8 min is fine.

v2 was approved unchanged. What it did:
- Opens on something the viewer has already noticed (the second visit to a site is instant).
- Uses one running story (a phone launch at 9 a.m. on an online store) and one analogy (library desk vs basement stacks) across every section.
- Builds intuition before terms; asks "why" out loud ("why delete instead of update?").
- Ties ideas to database concepts the viewer knows: buffer pool, hash map, binlog/WAL, races.
- Gives real numbers and one real incident (Facebook's 2010 outage).
- Ends with the interview answer plus the part candidates skip.

**Why:** a basic tutorial tone doesn't hold attention or stand out, and the series is also the user's own revision notebook.

**How to apply:** write every [[system-design-series]] long-form this way, at roughly 1,450–1,500 words (≈8 min at Brian/Qwen's ~186 wpm). Keep sentences short for TTS. See also [[useful-examples-not-toys]].
