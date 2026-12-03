---
name: google-500b-loss-short
description: "2026-11-01 explainatory-motion news Short \"Google lost $500B in one day\" (46.8 s, straight-news hook, own long-form voice, real foley); rendered + upload kit, not uploaded"
metadata:
  node_type: memory
  type: project
  originSessionId: 2866d370-c9a8-4e51-b59d-492de9fb34a0
  modified: 2026-11-01T09:57:50.910Z
---

2026-11-01: a Jensen-v2-style Short on Alphabet's Oct 29 2026 drop (−12.64%, ≈$500B, 2nd only to Nvidia's $589B).
- The user picked the **straight news hook** (option 2) over the myth-bust. Their voice choice: "my original voice which we use in long videos" = `nikhils-personal-voice` (switched in the scaffolded voice.py; new.py still defaults to personal_bold_voice).
- Output: `output/google-500b-loss/` holds `google-500b-loss.mp4` (the final, with real foley), `-synth.mp4`, upload.txt, credits.txt and 2 thumbs (thumb-1 "$500 BILLION / IN ONE DAY" recommended). Source: `src/hyperframes/videos/google-500b-loss`, thumbs in `src/hyperframes/thumbnails/google-500b-loss`. QA all OK (−14.0 LUFS, both reveals drop → boost). Not uploaded, and the user hasn't watched it yet.

Gotchas found (kit fixed where noted):
- **Repeated cue words:** a phrase cue resolves to the FIRST match after the scene start ("billion" hit "51 billion", so the tower stacked backwards). Use multi-word cues ("200 billion|+0.75").
- **sound.py bug fixed:** `real_types` containing "cut" muted EVERY synth cut, not only whips. Geothermal v3 has silent rush/drop/fly transitions because of it.
- Kit additions: phone counter `from`/`fmt` (d2)/`color`/`suffix`; bars `floor`.
- TTS said "search ads" as "such ad" (all 3 ASRs agreed); `voice.py --reroll vo:1` fixed it. Check the ASR words for key nouns.
- `npx hyperframes check` (unpinned) hung for 55 min; the pinned `npm run check` (0.8.212) finished in a few minutes. Kill orphan `hyperframes-owned-browser` chromes first.
- Google Finance and CNBC capture fine headless (5D chart, headline). Crop from a full-width DPR3 shot; clip coordinates shift between DPRs.

Related: [[explainatory-motion-skill]], [[google-geothermal-short]], [[jensen-myth-short]]
