---
name: shorts-feed-packaging
description: "Feed-first vs search-first packaging for Shorts: short spoken-line titles, two-line description with a question, broad tags, grid-legible thumbnails (2026-11-06)"
metadata:
  type: feedback
---

2026-11-06, for weight-space-60s-v3, the user asked for thumbnails, description and tags "in a way
that it should go to short feed instead of search".

**Why:** the channel's Shorts had been packaged like long-form search results — topic-first titles,
a keyword-heavy description, long-tail tags. That tells YouTube to file the Short under a query, and
the Shorts feed does not match on queries.

**How to apply:**
- **Title**: a spoken line that finishes the thumbnail, under ~48 characters so mobile shows all of
  it. No "Explained", no "in N seconds", no topic-first keyword stack.
- **Description**: two lines of plain prose, then a question to pull comments, then the CTA, then
  source and credits at the bottom. Three hashtags at most.
- **Tags**: broad topic words only (ai, machine learning, neural networks). Long-tail phrases are
  search bait for a query nobody types.
- **Thumbnail**: it never appears in the feed itself — only the channel grid, the Shorts shelf,
  search and the related rail, all of them tiny. Two to four huge words plus one dominant visual;
  check it at ~200 px wide before shipping (see the sheet-grid.png trick in
  src/hyperframes/thumbnails/weight-space-60s-v3).
- **Say the real lever**: feed reach comes from the first 2 seconds, swipe-away rate and rewatches.
  If a Short underperforms, re-cut the opening line before touching packaging.

Related: [[shorts-hooks-no-music]], [[thumbnail-research-first]], [[weight-space-60s-short]], [[publish-timing]]
