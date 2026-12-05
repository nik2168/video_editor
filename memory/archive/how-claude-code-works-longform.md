---
name: how-claude-code-works-longform
description: "2026-10-09 hub B0 '1000+ Hours of Claude Code, Explained in 9 Minutes': pure-animation SD-style long-form; project built, s1–s3 done + voiced + checked, waiting on user look approval before s4–s10"
metadata:
  node_type: memory
  type: project
  originSessionId: 51de7480-7878-4640-9501-e2ec779bed3a
  modified: 2026-10-09T01:57:50.840Z
---

On 2026-10-09 the user asked for the next long-form to be entirely about Claude, with **no screen recording, only animation and motion graphics**, like the System Design series. Choices they made: topic = **how Claude Code works inside**, look = **SD dark + #0A84FF unchanged**, voice = **Brian via Qwen**.

**Title (user's pick):** "1000+ Hours of Claude Code, Explained in 9 Minutes", the compression pattern from the model channel (see [[channel-strategy]]). I flagged that the hours number is the user's first-person claim, and they kept it. s1 and s10 of the script say "over a thousand hours". The runtime must stay at about 9:30 or less (estimate ~8:55). Alternates for the first-week title A/B: "Claude Code Explained in 9 Minutes (How It Actually Works)" and "What Actually Happens When You Hit Enter in Claude Code". Thumbnail: big "1000+ HOURS / 9 MIN", Claude theme ([[claude-theme-thumbnails]]).

**Plan** (approved): `~/.claude/plans/lets-plan-the-long-buzzing-marble.md`. Slug `how-claude-code-works`, 10 sections. One analogy throughout: a genius in a sealed room (model = genius, Claude Code = the assistant outside, context window = the desk, subagent = a second room, permissions = the guard).

**Where things are:**
- Script v1.1 (approved): `input/how-claude-code-works/script.txt`. Comment lines `# vis/src/trace` are skipped by `voice.py`.
- Real trace (local only, carries the user's setup): `input/how-claude-code-works/trace.jsonl` + `trace-summary.md`. Numbers: 4 API requests, 4 tool calls, 1 line changed; 113,531 input tokens sent, 94,545 (83%) read from cache; first request 27,488 tokens (this setup: 66 skills, 4 MCP servers); cache writes tagged 1-hour.
- Project: `src/hyperframes/videos/how-claude-code-works/` (copied from caching-v2; `voice.py` SAY map covers CLAUDE.md, MCP, API, JPEG, caching).
- New shared kit primitives (additive, reusable for B1/B2/B4): `RL.term(el, {title, lines})` terminal card and `RL.ctx(el, {w,h,segs})` stacked context-window bar with `set(cap, vals, {cached})`, plus `fmt`.

**Status 2026-10-09: RENDERED.** User approved the s1–s3 look ("its good, complete the video"), then s4–s10 were built.
- `output/how-claude-code-works/`: `how-claude-code-works.mp4` (1920×1080, 30 fps, 9:02, −14.9 LUFS, peak −1.6 dBFS, 43 MB), `thumbnail.png` (1280×720, Claude dark launch-card look: "Claude Code / 1000+ / hours, explained / in 9 minutes"), `how-claude-code-works.upload.txt` (3 titles, description, chapters, tags, pinned comment).
- Source: `src/hyperframes/videos/how-claude-code-works/` (10 sections, `hyperframes check` 0 errors), thumbnail source `src/hyperframes/thumbnails/how-claude-code-works/`.
- B0 row added to `docs/system-design-series.md` §0.
- **Not done:** upload, the 3 spoke Shorts (each script needs approval first), the end-screen elements (set in YouTube Studio; the last 20 s shows a "next: the cache, up close" card).
- The user has NOT yet listened to the full video. Ask them to listen for the "Claude" pronunciation.

**Voice gotchas (Brian via Qwen):**
- Qwen drifted on "Claude": eight segments came out as "clod / clogged / cloud". Two Whisper models (small.en and medium.en) agreed, so it was real. Fix: SAY map spells it "Clawd" (and "CLAUDE.md" → "Clawd dot M D") and the bad segments were re-rolled with `voice.py --reroll sec:idx`. Whisper then writes "Claude" or "clawed", and "clawed" is the correct sound. To audit a new video, re-transcribe and grep for `cl[aou]|claw|clod|clog|cloud`.
- Whisper spells numbers as digits ("20", "113,000", "80%", "20th") and "accept" as "except", so cues for them need `at.alt` fallbacks.
- Generation took about 45 s to 4 min per segment on 8 GB (heavy swap); 7 sections took about 35 min.

**Gotchas learned:**
- Whisper writes "1,000" for "thousand" and may drop apostrophes; use `at.alt([...])` and SFX list cues. SFX `word#N` counts every token occurrence, including ones inside other sentences ("code" appears in "Claude Code").
- Every element that enters via `A.pop`/`A.pill` needs `opacity: 0` in CSS, or it shows from frame 0 (`fromTo` has `immediateRender:false`). Anything absolutely positioned needs `position: absolute` (the `.rl-lbl` class is not).
- `check`'s layout pass catches overlaps and clipped text; the contrast pass wants at least 4.5:1, so grey labels need `#8e8e8e` or lighter on `#151515`.

**Why:** long-form must target Claude Code users ([[channel-strategy]]). Reusing the SD kit keeps cost down ([[system-design-series]]). Real measured numbers keep it from being a rehash ([[useful-examples-not-toys]]).

**How to apply:** script stays in professor tone with one running story ([[professor-tone-scripts]]). Re-check the docs-only facts on render day: 967K compact threshold, 0.05× cache-read price on Sonnet/Opus 5.5, sandbox default, 20 concurrent subagents.
