---
name: story-mode-meme-density
description: "2026-10-27 user said tech-job-2027 s2–s4 were boring (data-report tone, labels only); wants meme GIFs with caption text, big photo cutouts, 👉 on PDFs, conversational scripts — in every section incl. the cold open"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 895aba0e-3e34-4b6d-a596-ae5d16c9e42d
  modified: 2026-10-27T12:34:23.882Z
---

User feedback on tech-job-2027, after the first full render. The look was approved, but they said: "s2, s3, s4 doesn't feel natural at all, its boring… we will lose interest by end of 1st minute". They also said s1 was "lacking the memes, images cutouts". They shared screenshots of Fireship's Kimi video as the model.

**What they want in every Tech Report section, the cold open included:**
- A meme GIF beat every ~5–10 s:
  - Use a framed silent clip with a black caption bar above it ("MICROSOFT EMPLOYEES READING THE EMAIL:"), optionally with a big Lilita label and company logos stuck on.
  - Kit: `gv {src, cap, lab, logos}` in `src/hyperframes/kits/story/story.js`.
  - Clips come from `src/assets/memes/video` (45 clips) plus YouTube green-screen memes. GIPHY is blocked by the sandbox network allowlist.
- Big photo or meme cutouts layered over the evidence, e.g. Gigachads labelled SENIORS flanking a report crop (`co`).
- **A 👉 hand that slides in and points at the exact line** whenever a PDF, report or page is on screen, then steps line by line and slides out (`ev {point: [{p, at}]}`).
- Scripts that sound like a person telling a story:
  - questions, a first wrong guess ("AI ate them"), then the twist, then a reaction
  - not "In October 2018 there were 894 posts…" read like a report

**Why:** labels on a black canvas and dense data lines lose viewers in the first minute. The refs keep attention with a constant flow of funny, relevant visuals.

**How to apply:**
- Plan the meme beats in the script's ON SCREEN notes, and write each line conversationally before showing the script.
- Never leave a shot starting on an empty frame; the first label goes in at shot start.
- Re-voice only the rewritten sections ([[story-mode-user-notes-kimi]]).

Related: [[story-mode]], [[tech-job-2027-longform]], [[story-thumbnail-topic-text]], [[natural-spoken-scripts]].
