---
name: shorts-safe-zone
description: Shorts layouts must keep text and key props out of the bottom title/channel area and the right button rail
metadata:
  node_type: memory
  type: feedback
  originSessionId: be5c7b94-7aba-442c-aa67-871b1dae2fd5
  modified: 2026-11-01T05:09:58.571Z
---

In 9:16 Shorts, keep text and key props inside about y 180–1440 and x < 920 (on 1080×1920). The bottom ~25% is covered by the video title and channel name, and the right edge by the like/comment buttons. The user flagged this on 2026-11-01 for google-pays-apple (the AE build), when a Google podium sat at y 1690.

**Why:** the Shorts UI hides anything placed there.
**How to apply:** check every Short's layout against this box before showing frames; only the floor and background go below 1440. Related: [[explainatory-motion-skill]], [[google-pays-apple-short]].
