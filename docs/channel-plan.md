# Code Nik channel plan (2026-10-19)

## Context
The goal is a regular, returning audience, with long-form videos that teach something real. The
user's reference channels are Fireship, Jeff Su, Nate Herk, Better Stack, Shade of Code and Prof
Korupt, all short 16:9 videos told as stories. Everything is in English.

Weekly capacity is about 10 hours. Research was done on 2026-10-19 with live YouTube Analytics (data
through 2026-10-16), `yt-dlp` listings of 22 channels (about 700 videos) run through `/yt-viral` `swipe.py`,
15 YouTube searches, `hookscore.py` and `title.py`.

## 1. Audit: what our own data says (`/yt-audit`, `/yt-retention`)
- **The channel:** 13 subscribers and 6.8K views. Shorts brought 6,406 views and 11 subs. Long-form brought 240 views and **0 subs**.
- **Where views come from:** search is the #1 source (4,116 views). The top queries are "claude mods" (655),
  "claude code mods" (324), "claude skills" (87) and "best claude skills" (42). People find us when
  they're looking for an explanation.
- **Retention:**
  - Rate Limiter keeps **42% to the end**, the best of any video.
  - B0 (9 min) and Caching (8 min) both lose **43–44% in the first 10%**, which is a hook leak.
  - B0's hook spends 30 seconds listing what the video covers. `/yt-script` calls that "the single
    most common cause of the 0:30 cliff". Our long-form hooks scored 37–43 (WEAK) on `hookscore.py`,
    and the weakest property was STAKES.
- **The ONE fix:** long-form is too long and starts too slowly for a channel this size. Move to
  **3–6 minute 16:9 story videos** that open on the incident or result and have no agenda line.
- **Keep (it's working):**
  - the SD animation kit, since Rate Limiter has the best retention
  - real-incident hooks
  - search-phrase titles for Claude topics
- **Not yet:** 9-minute hubs, the hub-and-spoke linking chore, Hinglish, and big course-length tutorials.

## 2. What works in the niche (`/yt-viral`, multiple over each channel's own median)
| Pattern | Proof | Fits us? |
|---|---|---|
| **Compression: "X of Y in N minutes"** | Prof Korupt "3 Years of College CS in 3 Minutes" **476×**; Gaurav Sen "20 AI Concepts in 40 Min" 27×; Edmund Yong "800+ hrs Claude Code in 8 min" 16×; NeetCode "20 SD Concepts in 10 Min" 1.7M | Yes. Our B0 used this title but had a slow hook. |
| **Weird or true tech story** | Better Stack "Apollo 11 Code Is Open Source" **50×**, "Internet Is Torturing a Fruit Fly" 32×; Fireship's 5–7 min story-news | Yes. Real incidents are already our hook style. |
| **"X, Clearly Explained"** | Jeff Su "AI Agents, Clearly Explained" 5.4M (19×) | Yes. It's our teacher tone. |
| **Programmer culture and "build this instead"** | Shade of Code "Build These Projects Instead" 42×, 3-min videos | Occasional. |
| **"I tested X on N real use cases"** | Nate Herk's top videos, 15–38 min | Too long for 10 hours a week. Do a 5-min version only when a new model ships. |

**Search gaps** (top 12 results are weak, so we can rank):
- prompt caching: median 6K views
- Claude Code hooks: median 24K
- Claude Code vs Cursor: median 2K
- context window: median 52K

Crowded, so skip: MCP explained (median 541K, Chai aur Code and IBM), RAG, Kafka, "Claude Code tutorial for beginners".

## 3. The channel promise
**"Code Nik: real programming stories, explained in a few minutes."** Each video is one real event
or concept, animated in the SD kit, in the user's natural teacher voice.

The voice stays as is. In 2026-09 the user rejected a jokey Fireship *voice*, so we borrow Fireship's
pacing and topic picks, not the jokes. Every video still teaches the mechanism: the "actual value".

### Correction (user challenge, checked 2026-10-19): old incidents don't get searched
- **Nobody searches old incidents.** A search for "facebook 2010 outage" returns only the 2021
  outage, and "knight capital explained" has a median of just 218 views.
- **Old stories win through browse.** Kevin Fang (2.3M) and Daniel Boctor (366K) get views from the
  home feed, which needs an established channel with strong click-through. At 13 subs we don't get
  that browse traffic. Search is the one engine that works for us (4,116 views).
- **Fresh incidents do have demand while they're hot.** Fireship's CrowdStrike video got 2.5M,
  Cloudflare 763K and GitHub 998K, all within a day or two.

So every anchor must be **a topic people search for, told as a story**. An old incident is only
ever the **hook** inside a searchable video, the way the Facebook outage opens a caching video. A
brand-new outage becomes a "How It Broke" video only within 48 hours.

### Three recurring formats (a returning audience comes for a recognisable series)
1. **"Clearly Explained"**: 4–6 min, weekly anchor. One AI or dev-tool concept people search
   for, opened with a real story or incident, then the mechanism in the SD kit, then the lesson you
   can use.
2. **"N Concepts in N Minutes"**: 5–10 min, monthly. Compression videos have the highest outlier
   multiples in the niche, and they act as the binge-entry video for new viewers.
3. **"How It Broke" (reactive)**: 3–4 min, only when a major outage or AI incident is 0–2 days
   old. It replaces that week's anchor, and the SD kit is what makes a 48-hour turnaround possible.

Shorts: 2–3 cut from each anchor (`/yt-shorts`), with no music, and the payoff shown at frame 0.

## 4. First 8 weeks (`/yt-plan`, about 10 hrs a week = 1 anchor + 1 cheap + 2–3 Shorts)
Search competition is the median views of the top 12 results for the target query (lower = easier to rank).

| Wk | Anchor (16:9) | Searched as (competition) | Story hook |
|---|---|---|---|
| 1 | **Prompt Caching, Clearly Explained** | prompt caching explained (6K, weak) | the 40× cost of an idle session |
| 2 | **Claude Code Hooks, Clearly Explained (5 I Actually Use)** | claude code hooks (24K) | "Claude almost ran rm -rf" |
| 3 | **Why Claude Code Forgets: Context Windows Explained** | context window explained (52K) | the long session that went dumb |
| 4 | **20 System Design Concepts Explained in 10 Minutes** | N in N format (NeetCode 1.7M) | reuses caching and rate-limiter visuals |
| 5 | **Claude Code Skills, Clearly Explained (+ Build One)** | claude skills (our #2 query) | top-5 skills Short audience |
| 6 | **Claude Code Subagents, Clearly Explained** | claude code subagents (41K) | one task split across 3 agents |
| 7 | **Claude Code vs Cursor: Same App, Same Prompt** | claude code vs cursor (2K, very weak) | a real build, timed |
| 8 | **Every AI Concept a Developer Needs, in 12 Minutes** | N in N (Gaurav Sen 27×) | binge entry |

Floating slot: a fresh outage swaps in as "How It Broke".

**Titles:**
- All titles were checked with `title.py`, scoring 90–100 and staying under 60 characters.
- Mobile cuts at about 40 characters, so each subject sits in the first 40.
- Thumbnail text never repeats the title.

**Per video:**
- `/yt-script` and `hookscore.py`, aiming for a hook of 60 or more with stakes in the first line.
- `/yt-package`, then `/yt-seo` (the 3 queries the video should win), then `/yt-chapters`.
- After 7 days: `/yt-retention` on the Studio CSV, then `/yt-comment`.

**Facts:** every incident number is checked against the company's own postmortem before scripting.
Nothing gets invented (a `voice.md` rule).

## 4b. News lane (added 2026-10-19, after the user asked about Fireship-style news)
Our own news data (Analytics to 2026-10-16):
| Kind | Example | Views | First 3 days | Main source |
|---|---|---|---|---|
| **New feature people must learn** | Claude Code mods (launch day) | 2,367 | 45% | search 1,730, and it still grows |
| | Top 5 Claude Code Skills | 1,447 | 70% | search 1,127 |
| | $200 API credits | 342 | 72% | search 240 |
| **Model-launch news** | Opus 5.5 / Haiku 5.5 / Sonnet 5.5 / JEV | 46–135 | **85–97%** | Shorts feed, then dead |

The niche agrees. Model-launch news belongs to big channels (Fireship 3–6M, Nate Herk "I tested X"
400–560K), which win it within hours through subscribers and the home feed. A 13-sub channel can't
outrun them. A "how to use the new thing" video catches the search wave that follows, and keeps it.

**Rule: cover news only when it creates a search query.**
- ✅ **Cover within 48h:**
  - a new Claude Code / AI dev-tool feature (mods, skills, plugins, hooks, a new CLI flag)
  - a trending GitHub repo people will install
  - a big outage (How It Broke)

  Title it with the phrase people will type ("Claude Code X explained / how to use"), and
  explain how it works. The first viewers come for the news, and later ones find it through search.
- ⚠️ **New model releases:** only with a hands-on angle we can do on an 8 GB Mac ("I gave X the
  same 3 tasks in Claude Code"), 4–5 min. Never a benchmark recap, and label vendor numbers "their claim".
- ❌ **Skip:** drama, funding, lawsuits, "AI is over", and viral items with no mechanism to teach.

**Slot:** news takes the weekly "cheap one" (about 2–3 hrs), never the anchor.
- **Format:** a 2–4 min 16:9 explainer (counts as long-form) plus 1 Short cut from it.
- **Big launches:** a major launch (e.g. a new Claude Code primitive) may replace that week's anchor, and the planned anchor slides one week.

**Trend radar:** each morning, scan the Claude Code changelog, the Anthropic news page, the GitHub
trending page (daily, Python/TypeScript), the Hacker News front page, and the YouTube search
suggestions for "claude code …". Hand back at most 1 pick, with its search phrase. On demand only (user choice, 2026-10-19): run it when the user asks "what's trending?". No schedule.

## Verification
- **Weekly:** check the playground Insights tab.
- **Decision on 2026-11-16 (4 anchors in):**
  - Keep the plan if the anchors average at least 3× the old long-form median (about 50 views),
    keep at least 50% of viewers at 30 seconds, and gain at least 1 sub per 300 long-form views.
  - Otherwise swap the weakest format.

## 6. macOS lane + edit style v2 (added 2026-10-19)
- **macOS lane:** Rogi-style screen-recording videos with a developer angle.
  - **Why:** Rogi has a 28K median on 4.6K subs, and "macos tips and tricks" has a search median of 405K.
  - **Cadence:** the weekly anchor alternates, with an AI "Clearly Explained" on odd weeks and a Mac video (5–8 min) on even weeks. §4's weeks 2/4/6/8 become Mac videos, and the AI topics slide later.
- **Edit style v2:**
  - **Shots:** 3–5 s each, a real asset filling at least 60% of the frame, the camera always moving.
  - **Type and annotation:** big type, highlighter, rings and ✕ on real things.
  - **Personality and sound:** stickers, plus 1–2 short memes per video, and a whoosh on every cut.
  - **Target:** at least 10 cuts/min, measured with ffmpeg scene-detect. Today's B0 measures 0, Fireship 10.
  - **Look:** dark (A) vs paper (B), picked from 15 s style tests. Full rules are in the `edit-style-v2` memory.
