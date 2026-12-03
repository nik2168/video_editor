---
name: tech-job-2027-longform
description: "2026-10-27 Tech Report \"getting a tech job in 2027\" v2 RENDERED 6:46 (−14 LUFS, meme-heavy, s2–s4 rewritten) + SRT + 3 thumbs + upload kit in output/tech-job-2027; not uploaded; renderer rebuilt in src/hyperframes/kits/story"
metadata:
  node_type: memory
  type: project
  originSessionId: 895aba0e-3e34-4b6d-a596-ae5d16c9e42d
  modified: 2026-10-27T10:05:25.153Z
---

Story-mode long-form started 2026-10-27. Plan: `~/.claude/plans/we-need-to-create-encapsulated-balloon.md`. Project: `src/hyperframes/videos/tech-job-2027/`.

**User decisions:** angle "the door moved" (Microsoft buyout cold open → own HN 9-Octobers dig → where new-grad jobs are → junior redefined (IBM/PwC) → the new screen → 2027 plan), market US + India, viewer = students/new grads. Script v1 approved 2026-10-27 ("continue with the script").

**Assets in `input/tech-job-2027/`:** facts.md, `hn_dig.py` (+ cached hn-raw/, hn-october.csv), the SimplifyJobs README snapshot (10-27), and the Naukri Sep 2026 PDF + rendered pages (its text is vector art; read it via a pymupdf render).

**Key finding:** HN October posts 894 → 263. AI-mentioning posts stayed flat (153 → 159), and non-AI posts fell 741 → 104.

**Don't overlap** the live "Is CS Dead? (2027)" (Indeed 4.5%, SignalFire, FRED, learning-with-AI).

**Status (10-27, v2 done):**
- After v1 the user asked for more memes and cutouts (Fireship Kimi refs in `input/tech-job-2027/video_shorts ref/`) and a natural s2–s4 script. See [[story-mode-meme-density]].
- s2–s4 were rewritten (script v2; v1 kept as script.v1.txt) and re-voiced; 5 segments were re-rolled after the two-model Whisper check.
- s1 audio is unchanged, but it gained Homer, Mr Bean, Gigachad+IBM, Leo pointing and Travolta GIF beats.
- s2–s6 now have ~20 GIF beats with caption bars, Gigachad SENIORS flanking the Indeed crop, and a 👉 on every report line.
- Final files: `output/tech-job-2027/tech-job-2027.mp4` (6:46), SRT (209 cues), kit with new chapters, and thumbnail t4 (TECH JOBS IN 2027 + uncanny Mr. Incredible).
- Title: "Microsoft is paying people to leave... so who's hiring?"
- QA: cuts 8.1/min, changes 16.0/min, median 4.8 s, longest static 5.8 s. The framed GIFs undercount in study.py.
- Not uploaded.

**Pipeline built this session (reuse it):**
- **Shared renderer:** `src/hyperframes/kits/story/story.{css,js}`. Base recovered from the php2shell compositions, plus `sm` mode: ident, qc (quote clip with audio + punch-in), evs, ych chart, lgs, jd, end, and lab/stamp/px/ntag/box/bub labels, co cutouts, pt pointer, arw arrows.
- `src/tools/cutout.swift` (Vision cutouts) is rewritten.
- `voice.py`: `# CLIP <name>` lines leave a silent hole sized to the clip. It also has atempo 1.1 and GAP 0.1.
- `words.py`: transcribes in pieces around holes ≥ 2.5 s, because Whisper smears and hallucinates across a long silence. Second check with `--model medium.en`.

**Gotchas:**
- `capture.cjs` hides header/nav, and article titles often sit inside `<header>`, so use KEEP=1.
- Before a 2nd `pro.py` run, `touch -r raw/<id>.wav <id>.wav` for sections you did not re-voice.
- study.py "changes/min" only counts big frame changes. Small labels on black don't count, so raise it with more full-frame shots.
- Ashby is heard as "as we" even respelled; it's flagged for the user's listen.

Related: [[story-mode]], [[story-mode-user-notes-kimi]], [[leetcode-sorry-longform]], [[story-videos-log]].
