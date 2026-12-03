---
name: story-videos-log
description: "Status log of story long-forms before /story-mode (cs-worth-it-2027, vibe-coding-trap, php2shell + Short): live titles/thumbs, view baselines, faces used (no back-to-back reuse)"
metadata:
  node_type: memory
  type: project
  originSessionId: df11370f-eb9b-4c97-9580-348715a21c45
  modified: 2026-10-23T18:56:58.962Z
---

These were made before the `/story-mode` skill ([[story-mode]]). The full old notes are in
`.claude/old_skills/story-longform-v1/memory/`.

**cs-worth-it-2027** (2026-10-20, 6:04, `src/hyperframes/videos/cs-worth-it-2027/`)
- **Live:** "Is Computer Science Dead? EXPLAINED! (2027)" with thumbnail e1. Swapped via the API on
  2026-10-22. Compare views against 10-22.
- **Faces used:** Willem Dafoe (live e1), Sam Altman cutout (CC BY 2.0, an earlier variant).

**vibe-coding-trap** (2026-10-20, 5:58, `src/hyperframes/videos/vibe-coding-trap/`)
- **Live:** "Vibe coding has a security problem..." with thumbnail a1-hacked. Swapped 2026-10-22;
  the baseline was 43 views at the swap.
- Part 3 calls back to the CS video.
- **Faces used:** Jordan Peele sweating, Jonah Hill facepalm, Arnold side-eye, crying Tobey Maguire,
  Karpathy (CC0), Otto (an Airplane! still).

**php2shell** (2026-10-22, 4:41, `src/hyperframes/videos/php2shell/`, the newest pipeline to copy)
- **Not uploaded.** The kit is `output/php2shell/php2shell.upload.txt`.
- Recommended pair: "Is your website safe from PHP2Shell?" with thumbnail 4 (the CISA line +
  OFFLINE).
- **Honesty:** don't say "hacked", don't mention the NSA.
- **Faces used:** shocked guy, Tim Robinson, Michael Scott.

**php2shell-short** (2026-10-22, 54 s, 9:16, `src/hyperframes/videos/php2shell-short/`)
- **Not uploaded.**
- The story kit does 9:16 via `window.STORY_SIZE = [1080, 1920]`. It has the `flow` shot.

**kimi-k3-1-pro** (2026-10-24): the **first story-mode video**. The user adopted The Tech Report fully, and its build added the `sm` kit pieces. In progress; see [[kimi-k3-1-pro-longform]].

**Rule carried forward:** don't reuse a face from the previous story video's thumbnail.

**tech-job-2027** (2026-10-27, 6:50, story mode, `src/hyperframes/videos/tech-job-2027/`): rendered, not uploaded. The user picked their own reference layout (Fireship "FABLE BANNED" style): t4 TECH JOBS IN 2027 + uncanny Mr. Incredible (recommended). Older variants are Roll Safe (t1) and Fry (t2); t3 has no face. In-video cutouts: Roll Safe, Fry, Harold, monkey puppet, plus our paperclip drawing. See [[tech-job-2027-longform]].

**ai-bubble-pop** (2026-10-28/29, 6:02, story mode, `src/hyperframes/videos/ai-bubble-pop/`): remake of Fireship's "Did the AI bubble just pop?" in our words. Thumbnail t1 AI BUBBLE 2026 + Jensen Huang cutout (Commons). In-video people cutouts (Wikimedia Commons): Elon ×3, Jensen ×4 (collage), Zuckerberg, Satya, Dario, Altman; meme cutouts Fry, Roll Safe, Harold, Gigachad, Pablo, monkey, Leo, Dafoe scientist, skeptical kid, Pikachu. See [[ai-bubble-pop-longform]].

**Thumbnail refresh 2026-10-30:** all 5 public long-forms (prompt caching, Kimi, PHP2Shell, vibe coding, CS 2027) moved to the t4 layout via thumbnails.set. Sources in `src/hyperframes/thumbnails/refresh-2026-10-30/`; PNGs, old-thumb backups (`backup-old/`) and the view baseline at swap (`push.json`: 320/194/925/104/524) are in `output/thumb-refresh-2026-10-30/`. Faces: Roll Safe, Xi Jinping (Commons PD), Disaster Girl, sweating Peele, crying cat.
Batch 2 same day: MCP 100s (Fry), How Claude Code Works (Dario), Caching → text changed to CACHING EXPLAINED + the Money Heist Professor (user-supplied cutout), Rate Limiter (waiting skeleton), Claude Code Mods (Gigachad). Badge per series: "System Design" on cache + rate limiter. Baseline in `push-batch2.json` (10/102/60/85/102). Gotcha: a `?v=` query on i.ytimg.com URLs returns the grey "…" placeholder; fetch `maxresdefault.jpg` plain to verify a swap.

**Color faces 2026-11-01:** user wanted the cutouts in original color, not the B&W `.bw` filter (grayscale+contrast). `.bw` is now `filter: none` in all refresh pages and the inline grayscale on the Professor (#8) is gone. 9 thumbs re-pushed (Fry #6 was already in color) and checked live on maxresdefault; log in `push-color.json`, B&W PNG backups in `bw-2026-10-30/`. Gigachad (#10) is B&W in its source. Default from now on: faces in color.
