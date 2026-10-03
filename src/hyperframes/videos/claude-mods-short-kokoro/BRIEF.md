---
workflow: general-video
flow: companion
storyboard: no
message: "Claude Code just got mods: tiny TypeScript hooks that rewrite prompts, block tool calls, hide secrets and restyle the UI. Only install ones you trust."
destination: youtube-shorts
aspect: 1080x1920
language: en
length: ~35s
audience: developers using Claude Code, on YouTube Shorts
---

## Intent

Code Nik Short on the 2026-10-01 Anthropic announcement "Customize Claude Code with mods"
(https://claude.com/blog/claude-code-mods). Same house look as `claude-statusline-short`
(charcoal #1f2229, Claude orange #D97757, green #7ee787, Archivo Black captions, JetBrains Mono
kicker, hand-drawn SVG annotations, payoff on frame 0, last frame = first for the loop).

No screen recording and no voice memo this time: the voice is TTS (user will judge it and
may re-record), visuals are real captures of the Anthropic post plus a real, validated mod (`env-guard`).
Never fake the Claude Code TUI; real marks only (starburst, Clawd).

## Layout (1080x1920)

- y 230-350: kicker `// claude code · new today`
- y 380-600: caption band
- y 630-1450: hero card (blog capture / code card)
- below 1450: clear for Shorts UI

## Script (TTS, ~35 s)

Claude Code just got mods. A mod is a tiny TypeScript file that hooks into Claude Code, a bit like a
browser extension. It can rewrite your prompt, block a dangerous command, hide secrets from the output,
or even change how Claude Code looks. For example, this mod stops Claude from ever editing your dot-env
file. Even slash diff is now built as a mod. One warning: mods run with full access to your machine,
so only install ones you trust. Which mod would you build? Comment below.

## Assets

- assets/pages/*.png: headless high-DPR captures of claude.com/blog/claude-code-mods
- assets/mod/env-guard: the real mod shown on screen
- assets/logos, assets/sfx, assets/music: kit from claude-statusline-short ("Voxel Revolution", Kevin MacLeod, CC BY 4.0)
