---
name: second-channel-lane-test
description: "2026-10-06 audit of the 13.3K channel (now Rushborn @itsrushborn) + chosen 2-week A/B test, Hindi GTA-secrets Shorts vs Hindi/Hinglish coding Shorts, to pick its lane"
metadata:
  node_type: memory
  type: project
  originSessionId: 04385e6a-d714-42ef-9b50-e6ae44ddca89
  modified: 2026-10-06T16:01:16.538Z
---

**Audit (2026-10-06):** done read-only with the uploader token, which is now signed in to this channel, not Code Nik.
- **Lifetime:** 13.3K subs and 2.15M views, but 88% of those views came from one 2020 Free Fire Short.
- **Audience:** 96% India, ~50% male 13-24.
- **Subscribers:** the channel has had a net subscriber loss every year since 2022.
- **Recent views:** in the last 90 days, only 17 of 474 views came from subscribers, so the subs are dormant.
- **Coding videos** (MERN chat app 580 views, AI e-commerce 310, ESP32 78) came mainly from search. They're unlisted now.
- **Best recent upload:** a Hindi GTA V "hidden secret" Short, 760 views from the Shorts feed.
- **Code Nik's public page:** ~3 subs, 17 videos.
- **What the 13K actually buys:** the YPP 1,000-sub bar is already cleared. Before applying, private the old Free Fire music-status videos to avoid a "reused content" rejection.

**Decision:** the user was weighing a tech rebrand against staying gaming, and chose a **2-week A/B test** on this channel:
- 5 Hindi GTA-secrets Shorts (no raw gameplay)
- 3 Hinglish translations of Code Nik Shorts

The winner becomes the lane. Don't rebrand or delete anything until the test ends. Plan: ~/.claude/plans/so-i-m-logged-lovely-quilt.md.

**Hindi voice:** Qwen3-TTS doesn't officially list Hindi. Hindi takes were tested in the playground on 2026-10-06 (labels hi-*). Fallbacks are Chatterbox Multilingual and IndicF5.

**Why:** the user wants to use the 13K subs without splitting effort across two identical channels.

**How to apply:** compare the arms with yt.py insights at day 14. Relates to [[rushborn-channel]], [[youtube-uploader]] and [[shorts-hooks-no-music]].
