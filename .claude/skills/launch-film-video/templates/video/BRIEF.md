---
workflow: general-video
flow: companion
storyboard: no
message: "Claude Sonnet 5.5 nearly matches Opus 5.5, beats it on Terminal-Bench, and costs half of Opus / a fifth of Fable and Astra"
destination: youtube-shorts
aspect: 1080x1080
language: en
length: 39s
audience: developers following AI model releases
---

## Intent

The same Sonnet 5.5 story as `sonnet-5-5-short`, rebuilt in the style of `ref_video.mp4` (ElevenLabs' "ElevenAgents" launch film, 720×720, 60 s). The creator's decisions (2026-09-30):
- Keep the creator's own cleaned voice memo and script.
- Square 1080×1080, like the reference.
- The reference's motion language, recoloured to Claude colours.

The reference's look:
- paper #F3F0EE, blurred gradient fields, iridescent orbs joined by thin lines
- white cards and black pills that morph into each other while one camera follows the lines (one hard cut in 60 s)
- no captions; the UI text carries the words
- sound: an ambient bed with heavy sub-bass and no strong beat, and a UI sound on nearly every event

## Palette & type

- Paper #F3F0EE; ink #141413; lines #D3CDC8.
- Claude gradient (replaces the reference's teal/green): clay #D97757 → rust #9C4A2E → deep #3B1E14, with peach #F2B79A and cream highlights. Clay text on paper uses #C4633F for contrast.
- Dark stage #0E0D0C.
- Orbs:
  - Sonnet: cream, peach and clay.
  - Opus: orange and amber, from Anthropic's own icon.
- Type is Inter only: 700 + 400 wordmark "**Claude** Sonnet 5.5", UI text 18–32 px, and a big typed line at 110 px.

## Scene map (global seconds, anchored on memo words)

| t | VO | Reference beat | Shot |
|---|---|---|---|
| 0–2.7 | Anthropic just released Claude Sonnet 5.5 | logo on gradient | The Claude mark resolves, then the wordmark letter by letter from blur |
| 2.5–3.85 | which nearly matches | tunnel pill → code card | A glowing pill opens into an SDK card, `model: "claude-sonnet-5-5"` |
| 3.85–6.3 | Opus 5.5, launched last week | linked orbs | Sonnet ≈ Opus around a glass square; then a vertical pair with "Sep 22" / "Sep 28" |
| 6.3–8.1 | and outperforms it | lens merge | The orbs collide; the glowing lens opens to paper; "Outperforms Opus" types |
| 8.1–10.3 | on certain benchmarks | big type → prompt pill | The line shrinks into a pill, send, and it becomes a chip |
| 10.3–12.3 | On Artificial Analysis | "Start" node | Chip "Artificial Analysis", the camera follows the line |
| 12.3–16.4 | 56 … Opus leads by 2 … 58 | tests-passed scale | Counter to 56, Opus row 58, "+2" bracket |
| 16.4–20.9 | Fable 5.1 and GPT-6 Astra reach only 53 | channel fan-out | 4 buttons with the real icons; 53 · 53 land and dim |
| 20.9–25.6 | In coding … Terminal-Bench | Start tree + black pills | Terminal-Bench 4.0 → Opus 66.4% · Astra 57.9% · Fable 55.8% → black pill Sonnet 70.6% |
| 25.6–29.9 | half of Opus at $2 per million tokens | area chart | Opus $4 → ½ → Sonnet $2 |
| 29.9–33.7 | one-fifth the price of Fable and Astra | bubble cluster | $10 · $10 bubbles, $2 Sonnet, "⅕ the price" |
| 33.7–36.1 | Will you switch to Sonnet? Let me know in comments | gradient chat → glass phone | The question pill becomes the message; the reply types |
| 36.1–39 | (hold) | bars → logo end card | Two gradient bars → the Claude mark → lockup, tagline, "Let me know in comments" pill |

## Facts (verified 2026-09-30, see ../sonnet-5-5-short/BRIEF.md)

- **AA Intelligence Index v4.3.2:** Sonnet 5.5 56, Opus 5.5 58, Fable 5.1 53, GPT-6 Astra 53.
- **Terminal-Bench 4.0 (Anthropic's reported numbers):** Sonnet 70.6%, Opus 66.4%, Fable 55.8%, Astra 57.9%.
- **Input price per 1M tokens:** Sonnet $2, Opus $4, Fable $10, Astra $10.
- **Release dates:** Opus 5.5 on Sep 22, 2026; Sonnet 5.5 on Sep 28, 2026.

## Audio

- **Voice:** `assets/audio-clean.wav`, the house fx chain.
- **Music:** "Impact Andante" by Kevin MacLeod (incompetech.com, CC BY 4.0).
  - Chosen out of 8 candidates as the closest match to the reference's separated bed: band balance and a weak beat.
  - It plays from 126.3 s, so its natural ending falls under the end card.
  - It sits at −24 LUFS and is carved under the voice at strength 0.5, with the EQ dips only (no level lane).
- **SFX:** `assets/sfx/build-sfx.py` synthesizes a UI kit (glass ticks, soft keys, swishes, glides, a counter tick-up, bloops, sub hits, an air swell) and adds Pixabay sounds (sparkle, chime, whoosh, bubble, pops, impact). It pre-mixes 208 cues into `assets/sfx/sfx-stem.wav`. To change a cue, edit the list and rerun the script.
