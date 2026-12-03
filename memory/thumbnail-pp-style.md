---
name: thumbnail-pp-style
description: 2026-11-20 user standard for Code Nik story/news thumbnails from now on = layoffs "LAYOFFS ++" style (person left + buffering spinner, Anton title right, arrow into white app tiles, red stat)
metadata:
  type: feedback
---
User 2026-11-20, showing output/layoffs-2026/thumbnail-1-layoffs-pp.png: "i need this type of thumbnail, also we going to follow these type of thumbnails now on".

The grammar (template = src/hyperframes/thumbnails/layoffs-2026/t4-layoffs-pp.html; first reuse = thumbnails/anthropic-ipo/t3-ipo-pp.html):
- near-black bg, warm orange glow top-left + red glow bottom-right
- the story's person as a big cutout on the left (looking toward the text, cropped at the bottom edge), white 8-dot buffering spinner resting on the crown
- 1–2 words in white Anton ~132px top-right (topic words, see [[story-thumbnail-topic-text]])
- a hand-drawn-feel white arrow from the title into a 3×2 cluster of slightly rotated white rounded app tiles with BRAND-COLOURED logos (simple-icons are black → recolour with CSS mask; Google = 4-colour G)
- one red Anton stat under the tiles (−142,000 JOBS / −$104B LOSS)

**Why:** user picked it as the channel's look. **How to apply:** build every new story/news thumbnail from this template first; shoot with shot-pp.cjs (puppeteer path ~/.npm/_npx/206c363bdf73dd9c). Supersedes the Fireship-style text thumbs for these videos.
