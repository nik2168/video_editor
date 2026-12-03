---
name: channel-strategy
description: "2026-10-19 Code Nik plan v2: search-led short 16:9 story explainers (Clearly Explained weekly, N-in-N monthly, reactive How It Broke); replaces 10-07 hub & spoke; plan in docs/channel-plan.md; decision 2026-11-16"
metadata:
  type: project
---

On 2026-10-19 the user asked for a long-form plan built to grow a regular audience by giving real value. They named Fireship, Jeff Su, Nate Herk, Better Stack, Shade of Code and Prof Korupt as models: short 16:9 videos told as stories. English only, about 10 hours a week. The full plan, research and 8-week list are in `docs/channel-plan.md`.

The data (analytics through 2026-10-16, 13 subs):
- Long-form brought 240 views and 0 subs. Shorts brought 6.4K views and 11 subs.
- Search is the #1 source at 4.1K views. Top queries: "claude mods", "claude code mods", "claude skills".
- Rate Limiter keeps 42% of viewers to the end. B0 and Caching lose about 43% in their first 10% (hook leak; their hooks are slow agenda lists).

The decision is 3 recurring formats, all 16:9:
1. **"Clearly Explained"**, 4–6 min, weekly. A searchable concept opened by a real story.
2. **"N Concepts in N Minutes"**, monthly.
3. **"How It Broke"**, reactive, made only when an outage is 0–2 days old.

Each video also gets 2–3 Shorts cut from it.

The user pushed back on old-incident videos ("nobody looks for facebook 2010 in 2026"), and the data agreed:
- Searches for old incidents are near zero ("knight capital explained" median: 218 views).
- Old-story channels like Kevin Fang win through browse, which a 13-sub channel doesn't get.

**Why:** search is the only discovery engine that works at our size, and short videos with a fast hook fix the retention leak.

**How to apply:**
- Every anchor must be a query people search for. An old incident appears only as the hook.
- Weeks 1–8: Prompt Caching → Hooks → Context Windows → 20 SD Concepts → Skills → Subagents → Claude Code vs Cursor → Every AI Concept.
- The hook must score at least 60 on hookscore, with no agenda line.
- Decision on 2026-11-16: anchors must average at least 3× the old long-form median (about 50 views) and keep at least 50% of viewers at 30 s.
- Keep the teacher voice ([[natural-spoken-scripts]]) for explainers. Story videos (The Tech Report) use clean Fireship-style wit, per [[story-mode]].

Related: [[youtube-agent-skills]], [[system-design-series]], [[professor-tone-scripts]].

**News lane (added 2026-10-19).** The user asked about Fireship-style news. Our data:
- Feature news that creates a search query wins: mods launch-day 2,367 views (1,730 from search), Skills 1,447, $200 credits 342.
- Model-launch news dies: Opus, Haiku and Sonnet 5.5 and JEV got 46–135 views, 85–97% of them in the first 3 days.

How to use it:
- Cover only news that creates a "how to use X" search, within 48 h, as a 2–4 min 16:9 explainer plus 1 Short, in the weekly "cheap one" slot.
- Cover model launches only with a hands-on angle.
- Skip drama and funding stories.
- Trend radar is **on demand only**: when the user asks "what's trending?", scan the Claude Code changelog, Anthropic news, GitHub trending, the HN front page and YouTube "claude code" suggestions, then give 1 pick with its search phrase. See §4b of `docs/channel-plan.md`.

Story long-forms (2026-10-24): the `/story-mode` skill, series "The Tech Report" ([[story-mode]]).
