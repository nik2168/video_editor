---
name: ai-bubble-pop-longform
description: 2026-10-28 Tech Report remake of Fireship "Did the AI bubble just pop?" (~6 min, own voice, Pixabay stock, full-bleed memes); facts + script v1 in input/ai-bubble-pop, awaiting script approval; story-mode skill v2 to follow
metadata:
  type: project
---
Started 2026-10-28. Plan: `~/.claude/plans/users-nikhilkoshal-documents-video-edit-lucky-possum.md`. Ref: `ref_video/vidssave.com Did the AI bubble just pop? 720P.mp4` (5:25, 9.8 cuts/min, 28.1 changes/min); transcript + sheets in `input/ai-bubble-pop/ref/`.

**User decisions:** same beats in our own words (no Fireship lines, no crude gags); approved corrections said simply (one number per sentence, detail on screen); Mythos/Haiku incidents credited to Anthropic's earlier reports + real S-1 "four models… 10 to 34 hours" line; OpenAI ETH + 2025 hacker case kept with caveats; real Jensen clip (not "insatiable"); expansion = circular-financing deep dive + what it means for devs; stock from Pixabay (`PIXABAY_API_KEY_VIDEO` in .env; Pexels has no key).

**Status (2026-10-29): RENDERED** output/ai-bubble-pop/ai-bubble-pop.mp4 (6:02, −14 LUFS; QA 12.3 cuts/min, 23.7 changes/min, median 3.8 s), SRT (201 cues), upload kit (title pick: "Anthropic lost $80B in six months... is this the pop?", since the thumbnail says AI BUBBLE 2026), thumbnail t1 (AI BUBBLE / 2026 + Jensen cutout). Not uploaded. Listen flags: "CoreWeave" may sound like "Core wave"; s5 "murder-tip".
User feedback after the look test: "use those image cutouts as much as possible, with memes" (Fireship-style Elon slide-ins, Jensen collage). Done with Wikimedia Commons people cutouts plus meme cutouts, 46 beats; now a story-mode rule (edit.md §3).

**Kit added (src/hyperframes/kits/story):** dia (money-flow diagram with dim/snap/coins/loop), lg logo stamps, glitch cut; sfx.py cues for them.

**Gotchas:** EDGAR blocks curl, so save the S-1 with build/probe.cjs --save and capture from file://; capture.cjs now matches on textContent (big filings drop offscreen text from innerText) and skips zero-height nodes; the founders' letter is page images (pg6 = "underpromise and overdeliver"); Pixabay 403s the Python user agent; simple-icons SVGs are black, so recolour them for the dark canvas; build/style-test.sh renders one section.

Related: [[story-mode]], [[story-mode-meme-density]], [[tech-job-2027-longform]], [[corrections-spoken-simply]].

**2026-10-30 repack before going live:** tech-job-2027 is the channel's best performer (1.3K+, still growing). Its live pair is t4 TECH JOBS IN 2027 + uncanny Mr. Incredible, with the title "Is it actually impossible now? The Real Truth". So 3 pairs were made in that formula, all in the upload kit: t2 uncanny Mr. Incredible ("Is it actually popping now? The Real Truth"), t3 Harold + POPPING? ("Who's really paying for all those GPUs?") and t4 Jensen B/W ("Anthropic lost $80B…"). Video id o1fXfTZXKeQ was still private. The pick gets applied via `make upload SLUG=ai-bubble-pop TITLE= THUMB=`.
**Final pick (10-30, scheduled for 7:30 PM IST that day):**
- Thumbnail t7 "AI / DEBT / BOMB": pixel AI plus the Claude/OpenAI/Gemini/X logos, Jensen B/W, a red falling line, and a white arrow that stops short of the line. User's style refs: Fireship "debt" chart and "AI GAME OVER" logo row.
- Title "AI bubble is bursting...", the user's own call, accepted despite the AI-word overlap with the thumbnail.
- Set via a direct videos.update. `make fill` failed because the kit description plus chapters is 5,728 bytes, over the 5,000 limit, and `--title` takes a kit index, not text.
- The YouTube refresh token had expired; the user re-authed.

**2026-11-02 thumbnail swap:** live title is now "Why Hasn’t The AI Bubble Burst (Yet)?". Thumbnail replaced with t9 "It's Close." (money-loop circle of labs ↔ big tech, crying Wojak right, dark bg), modelled on a user-sent ref; set via thumbnails.set.
