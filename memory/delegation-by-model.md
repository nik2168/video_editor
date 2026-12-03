---
name: delegation-by-model
description: User wants video builds split across cheaper subagents (Haiku/Sonnet/Opus) with the main model keeping decisions; 16:9 master first, Short derived
metadata:
  type: feedback
---

On video builds, hand repetitive work to subagents by capability (Haiku: scouting/downloads/kits; Sonnet: world look, voice, SFX, renders, portrait reframe; Opus: hard animation code) while the main model keeps script, selection and approval decisions.

**Why:** user asked 2026-11-12 ([[cat-horror-short]]) for "the best at the optimal costs" and wants the process repeatable for more such videos on an M1 Air 8 GB.

**How to apply:** narrow briefs with file ownership, budgets and memory gotchas; never two ML jobs/renders/headless grabs at once ([[no-parallel-ml-jobs]]); build 16:9 as master with aspect as a parameter, let a subagent do the 9:16 pass; pick light models (tris/texture budget).

2026-11-12 result on cat-horror: ~1.9M subagent tokens (Opus animation ~750K). User felt it used more tokens than a single session would. Lessons: skip Haiku for sourcing that needs judgement (its SFX pass had to be redone); cap animation at one fix round then lock picture; reports/briefs are real overhead, so fewer, larger jobs.
