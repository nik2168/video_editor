---
name: layoffs-2026-longform
description: 2026-11-07 story long-form on 2026 layoffs; v2 (11-08) = world/company framing only, real stock, ≤2 uses per asset, soft SFX; build/shots_v2.py
metadata:
  type: project
---
Plan: `~/.claude/plans/lets-plan-our-next-moonlit-dahl.md`. Files: `input/layoffs-2026/{script.txt,facts.md}`.

**User decisions (2026-11-07):** keep their framing (three causes: costs, restructuring, AI rising → human cost → "are companies moving too fast?"); Alex Turner section cut; Canva gets a full beat incl. the exit offer (6 months' pay, 12 months' health cover, coaching, $10K grants); India with real Oct numbers; **no chapters** (no cards, no chapter timestamps); voice Mark/Qwen clone; CODE; dark intro, no series name; edit in HyperFrames (story kit), not FCP — user 11-07 "leave it edit via hyperframe for today".

**Fact traps:** Oracle "tens of thousands" → ~21K (filing, reported); Nike/GM/Citi dropped; Innodata ~550 is employee-sourced ("reportedly"); TechM +5,446 not in the People Matters article; Inc/TheStreet/Fast Company/StreetInsider return 403 to fetches.

Related: [[story-mode]], [[tech-job-2027-longform]], [[code-intro]].

**2026-11-08 RENDERED:** `output/layoffs-2026/layoffs-2026.mp4` (5:53, -14 LUFS) + `layoffs-2026.en.srt` (168 cues). QA: 11.4 cuts/min, 23.3 changes/min, median shot 4.1 s, longest static 6.5 s. Project `src/hyperframes/videos/layoffs-2026/` (build scripts from ai-bubble-pop, voice.py from geothermal v3 with an A.I.-aware sentence splitter). Shot lists: v1 from a scratch script, v2 from `build/shots_v2.py` (edit that, then section.py → assemble → sfx → assemble). No thumbnail or upload kit yet; not uploaded.
Gotchas: Qwen take length check misses dropped endings, so diff the script against the words json; zsh `for p in "a b"` needs `${=p}`; Fortune capture needs W=dom; story kit `.bars` now fits 4 bars.
**2026-11-08 upload-ready:** kit `output/layoffs-2026/layoffs-2026.upload.txt` (3 titles, sources + honesty notes, no chapters, 15 tags, pinned comment), thumbnails t1-bezos (recommended), t2-perkins, t3-harold in the LAYOFFS / 2026 layout with no badge (sources in `src/hyperframes/thumbnails/layoffs-2026/`). Suggested publish Tue 10 Nov 14:00 UTC. Not uploaded.

**2026-11-08 v2 (user review):** NO India framing at all (user: don't say "home" or India; world jobs + company names only; TCS/Infosys/Wipro OK as companies). s5 rewritten as "the part the headlines miss" (IT services giants hiring vs Wipro, Oracle/Microsoft/Innodata, silent layoffs); EMI → "rent, or loan payment"; s1 open loop "where the salary money is going" paid off by the distracted-boyfriend meme in s4; s4 twist "you'd guess A.I. — it's not, it's money". All AI-generated b-roll replaced by real Mixkit footage; captioned memes made by `build/memes.py` (Impact); shot lists now from `build/shots_v2.py` (asserts ≤2 uses, no banned memes, no India text); `build/sfx.py` = soft pop/swish only, ≥3 s apart. See [[story-asset-rules]].
