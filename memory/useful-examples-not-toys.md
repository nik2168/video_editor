---
name: useful-examples-not-toys
description: "Script feedback 2026-10-03 — don't reuse a Short's script/angle for long-form; demo examples must be genuinely useful to every user, not toy demos"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 813b0b7b-66a6-436c-a144-8406334656a8
  modified: 2026-10-03T14:49:49.390Z
---

The user rejected script v1 of the long-form mods video: "don't make this script like the short, the .env example is too basic, we need to use some mods example which can actually help viewer, and is pretty useful and common for all the people using claude code".

**Why:** viewers come from search wanting practical value. A toy demo (a 10-line mod that blocks `.env` edits) and a news-style opening ("X just got mods") read as a rehash of the Short.

**How to apply:**
- Open long-form scripts with a problem the viewer actually has.
- Build them around real, installable tools that solve common pain. For mods, that meant Anthropic's samples: Blast Radius (risky commands), Token Weather (context window) and Replay Theater (review edits), plus a self-built mod that's broadly useful (time/tokens per answer).
- Don't recycle a previous video's examples.
- Also: when the user says they already made something (e.g. a voice take), find and use it instead of regenerating it. See [[claude-code-mods-longform]].
