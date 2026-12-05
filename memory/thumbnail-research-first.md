---
name: thumbnail-research-first
description: 2026-11-03 user wants thumbnails researched (outlier ratio of similar videos) and delivered as 3 iterations that carry the title's promise
metadata:
  type: feedback
---

**PARTLY SUPERSEDED 2026-11-15:** research still applies, but deliver ONE pick, no Test & compare ([[no-ab-thumbnail-tests]]).

On the geothermal long-form (2026-11-03) the user threw out two thumbnails and asked to "plan 3 thumbnail iteration after research and click rate on existing such videos". The thumbnail should carry the same idea as the title.

**Why:** the rejected thumbs were designed from the style ref (Cleo layout) and never said what the title promised. The user wants packaging decided by what's working in the niche.

**How to apply:**
- Research before designing. Use `uvx yt-dlp "ytsearch25:<topic>" --flat-playlist -J` to find similar videos, then each channel's last 40 uploads for its median. Rank by views ÷ median; CTR isn't public, so say the ratio is the stand-in.
- Make 3 distinct concepts, sized for YouTube Studio "Test & compare":
  1. a concept image with no face
  2. a famous face + red arrow + 2-word headline
  3. the channel house style
- Each must show the title's promise. Lint pairs with .claude/skills/yt-package/title.py.
- Never let a title claim something the video contradicts.

Related: [[story-thumbnail-topic-text]], [[google-geothermal-long]].

**2026-11-03, round 2:** the user sent 5 screenshots of what tops "AI data centers" search and asked to follow those thumbnails and titles, "clean and high quality like these":
- Economics Explained: torn stat labels + gradient arrows
- Patrick Boyle: face + giant yellow word + dusk subject
- Business Insider: aerial split + blue boxes
- Tomorrow Engineered: face + red arrow + white/yellow condensed
- Economy Media: aerial + sentence + red box

**Rule:** copy the search leaders' layout and title shape, and turn the promise positive. They sell the problem; our video is the answer.

**Quality bar:** one sharp real photo filling the frame, condensed type, no drawn cutaway art, cutouts with no sticker outline (erode the matte and remove color spill).

**Verify** with a mock YouTube feed: each reference beside ours, screenshotted with shot.cjs, plus a 168 px phone strip.
