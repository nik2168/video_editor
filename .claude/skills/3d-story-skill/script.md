# Script: how the approved film talks

The M1 script (`src/hyperframes/kits/3d-story-kit/examples/m1-air-still-good/script.txt`, about 1,560 words, 8:19 at
rate 0.96) is the model. Read it whole before writing a new one. These are its rules.

## Shape (~1,300–1,700 words for 7–9 min: M1 = 1,564 words → 8:19 including clips, ~3.1 words per final second)
| Part | Job | M1 example |
|---|---|---|
| Cold open, 30–40 s | Own footage of the subject, then a concrete test, then the question | "This is the MacBook Air Apple sold in twenty twenty… So let's throw a triple-A game at it." → "There is no fan. Apple took it out." → "So how does a laptop with nowhere to blow that heat keep up?" |
| History, 1–2 chapters | Why the problem existed, told through people and dated events, with official clips | the Intel years, Jobs's 2008 envelope, Jobs 2005 and Cook 2020 switch clips |
| Mechanism, 3–4 chapters | "Three ideas", each with one 3D scene per step and an everyday analogy | cores (the bodybuilder moving one envelope), one frame through the chip, media block |
| Payoff in numbers | One independent measurement, with its source on screen | Tom's Guide 9:31 vs 14:41 |
| Today | What changed since, and the honest limits | Rosetta ending, macOS 27, M5, memory pressure, price of the new cheap model |
| Close, 20–30 s | A verdict in one line, a callback, and one question for the comments | "Loud. Hot. Heavy." → "This one was none of them." → "What would actually make you replace yours?" |

## Sentence rules
- **Claim → named source → one-line consequence.** "When iFixit opened the new Air, the fan really was gone. In its
  place sits a flat aluminum heat spreader…" The source is named in the voice, and its page appears on screen.
- **Complete spoken sentences**, the way a person explains to a friend. No clipped fragments, no "Here's the thing".
  Run `/humanizer` last (no "not X but Y", no triads for rhythm, no one-line morals).
- **Each chapter ends on a bridge**, a question or a turn that the next chapter answers: "To answer that, we have to
  look at the laptops Apple made before this one."
- **Plant and pay off.** Something shown early returns later: the 2008 envelope comes back in the bodybuilder gag
  ("A bit much for one envelope").
- **One running example** carries the mechanism chapters (M1: one frame of the game, followed through the chip).
- **Corrections and caveats stay short in the voice**; the nuance goes on screen. Prices name their market.
- **Every sentence must be showable.** If you can't name the picture for a line, cut or rewrite the line. Write a
  `# ON SCREEN:` comment under each `## section` listing the planned visuals.

## File format (`videos/<slug>/script.txt`)
```
# Title                        <- comment lines start with "#"
## opening                     <- a section; its id keys SHOTS, CHAPTERS, leads/tails
# ON SCREEN: what we see        <- comments for the editor, ignored by the voice
This is the first paragraph. Sentences are grouped up to ~170 characters per voice take.

[beat]                          <- 0.6 s pause (replaces the sentence gap)

The Air started as a stunt. In January two thousand eight, Steve Jobs walked on stage holding an ordinary office envelope.

# CLIP clip-jobs-envelope       <- a hole the length of assets/clips/clip-jobs-envelope.mp4; the clip plays with its own sound
```
- **Spell numbers as spoken**: "nine hundred and ninety-nine dollars", "twenty twenty". Shot anchors match this
  spelling.
- **Pronunciations** go in `video.json` `"voice"."say"` as `[regex, spoken]` pairs, and the script stays readable:
  `["\\bM1\\b", "M one"]`, `["\\bmacOS\\b", "Mac O S"]`, `["\\biFixit\\b", "eye-fix-it"]`, `["\\bU\\.S\\.", "United States"]`.
  Anchors are matched after this mapping, so write anchors as they appear in the script.
- **Quote clips**: 3–12 s each, cut so they start on the first word and end after the last word (sources.md). The
  narration before a clip sets it up ("Fifteen years later, Tim Cook announced the next move.") and never repeats it.

## Length and pace
`video.json` `voice.rate` (0.96 for M1) slows or speeds every take in `timing.py`. Don't go below ~0.94: the user
rejected a 0.72x stretch. Earn length with new examples and evidence, not slower speech. Plan length as
words / 3.1 seconds (M1 measured: 1,564 words, 499 s with five quote clips, leads and tails included).
