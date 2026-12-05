---
name: claude-theme-thumbnails
description: "2026-10-09 thumbnail style for Claude Shorts: dark like the videos, modelled on Anthropic's model-launch card (warm glow → black, white starburst, stacked title); ONE per Short"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 924a0182-144f-43c3-8988-a86c110ea01a
  modified: 2026-10-09T01:15:31.396Z
---

**SUPERSEDED:** story/news thumbnails use [[thumbnail-pp-style]]; see [[rules-code-nik]].


On 2026-10-09 the user revised thumbnails for [[haiku-5-5-short]] and [[claude-api-credits-short]] twice.

1. **First request:** Claude theme, ~20% more top margin with the bottom unchanged, a large Claude logo, plain titles ("Claude's New 5.5 Model is the cheapest" / "Free Credits For Claude …"), a green $ icon with the numbers, and **one thumbnail per Short**.
2. **The cream/serif version was rejected:** "nope the theme should be black matching videos, and same matching videos text, and logo should have a background". They gave Anthropic's "Claude Haiku 5.5" launch card as the exact reference: a warm blurred orange/pink glow fading to dark, a white starburst centred on the glow, stacked title, and a "New" badge top-left.

**What shipped** (`src/hyperframes/thumbnails/<slug>/claude-dark-thumb.css` + `t-*.html`, output `output/<slug>/thumbnail.png`):
- the videos' #0b0c0f stage with blurred blobs (#d97757, #eea08f, #b8454a) fading to black by ~74%, plus the videos' 90 px grid in the lower half
- a "New" badge at 84/84
- a white starburst (230 px, with glow) on the glow
- **headings as on the reference card** (the user asked "use same text as per screenshot in headings"): white Fraunces 500 serif (opsz 144, SOFT 30) in title case, a small "Claude" line over the big name ("Haiku 5.5", "Free Credits"), then a smaller third line ("is the cheapest", "for Max & Team"). Orange text didn't read on the glow, so orange stays on the pill border and keyword.
- a `.stack` flex column with each line auto-fit to 940 px
- a green #2ead57 "$" coin plus a #7ee787 number
- a dark pill with an orange border

**How to apply:** for the next Claude/Anthropic Short, copy `t-haiku.html` and the CSS, change the 3 title lines, the number and the pill, then run `node shoot.cjs out t-x.html`. Make one thumbnail only, unless asked for more.
