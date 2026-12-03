---
name: peer-messages-need-approval
description: "Never send review notes or new instructions to a peer session (Fable/Sonnet) without the user's explicit OK; the user reviews peer output themselves"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4a3840ab-9b80-4618-9dd8-bb2ed9b6de98
  modified: 2026-11-20T19:02:09.487Z
---

Don't message a peer session (e.g. the Fable peer video-editor-bf) with feedback, review notes or new instructions unless the user approved that exact message. Show the user the draft first.

**Why:** On 2026-11-21 I reviewed the Fable peer's time-freeze v4 sheets and sent it fix notes on my own. The user said: "you don't send anything to fable without my approval, just revert these only i will check". I had to send a retraction.

**How to apply:**
- When a peer reports progress, read its sheets and give the user my take in chat.
- Draft any peer message for approval.
- An approved brief (e.g. "send the plan to the peer") covers only that brief, not the follow-up reviews.

Related: [[delegation-by-model]], [[time-freeze-short]].
