---
name: mcp-in-100-seconds
description: "2026-10-15 16:9 'MCP Explained in 100 Seconds' (1:51), generic framing, own Qwen voice, SD kit + music bed + 100 s countdown clock; rendered, not uploaded"
metadata:
  type: project
---

Slug `mcp-in-100-seconds` (src/hyperframes/videos/, input/, output/, src/hyperframes/thumbnails/). Built by Sonnet 5.5 from an Opus plan (`~/.claude/plans/lets-make-a-long-snoopy-quasar.md`), copied from the bidding Short with the 16:9 `assemble.py` from how-claude-code-works.

**Story (7 sections):** hook "everyone says install MCP servers, nobody explains it" -> model boxed in -> N x M (12) -> one standard (7), USB-C -> what a server is (get_order / issue_refund) -> one real request (support bot, order #4521, src/tools/list, src/tools/call) -> local vs remote, server holds the keys -> recap + subscribe. Script is the user's approved natural-sentence style ([[natural-spoken-scripts]]).

**User decisions:** hook "nobody explains it"; explain MCP **generically** (production LLM apps -> existing systems -> tools), not tied to Claude Code; soft Voxel Revolution bed; ending like the bidding Short (series ghost cards + subscribe pill + bouncing arrow). Voice take s1 approved by listening.

**Output:** `output/mcp-in-100-seconds/` mp4 (1920x1080, 111.2 s, -14.0 LUFS, -1.5 dBTP), thumbnail.png (1280x720, SD dark: dot-matrix MCP / IN 100 SECONDS / AI->MCP->DB card), upload.txt (titles, chapters merged to >=10 s each, description, notes). Not uploaded. The Top-5 MCP Short it links in the pinned comment was still private.

**New in the pipeline (reuse for the next 100-second video):**
- `build/chrome.{css,html,js}` + markers `/*@CHROME_CSS*/ <!--@CHROME--> /*@CHROME_JS*/` expanded by assemble.py: shared badge + a seek-safe 100 s countdown ring (`T0/CLK0/CLK1` consts injected into every section from the voice-file pre-pass).
- Logos: Simple Icons 16.35.0 via jsdelivr (white via `fill`), `openai/microsoft/slack` 404 there so Wikimedia SVGs + CSS invert.

**Gotchas hit:**
- Qwen slips real words: "live online" came out "leave online" and "apps" as "upset ones"; "I explain" as "explained". Check each take with TWO Whisper models (small.en + `-m medium.en`); if they agree it is real, re-roll (`voice.py --reroll sec:idx`), re-polish, `words.py`.
- small.en tail timestamps can run past the audio on a rushed last sentence (s5 "work" at 24.0 s in a 23.4 s file); medium.en was right, so write medium words JSON for that section. Cues must also be alt-listed for splits ("and tropic", "input", "key").
- `nohup ... &` renders die with the tool shell (`render_cancelled_parent_exited`); use `run_in_background`. Render took 3 min for 111 s.
- Safety check blocks `rm` with relative globs or unquoted vars; build a new project by copying only needed files instead of copy-then-delete.
- `assemble.py --words` only transcribes sections that already have a src html; use `build/words.py`.

See [[system-design-series]], [[bidding-system-short]], [[voice-tts-tooling]], [[channel-strategy]].
