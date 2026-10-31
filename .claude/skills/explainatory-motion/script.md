# Script: explainatory-motion

The script drives everything: every set changes on a spoken phrase, every slam lands on a word, and every reveal
is a sentence the bed drops out for. **Write so each beat has a picture and a number.**

## Format of `input/<slug>/script.txt`
```
## vo
Everyone thinks Jensen Huang got rich selling graphics cards to gamers. That's actually wrong. ...
# CHAPTER the-money          <- long-form only: a comment line, never spoken; marks where a new section starts
In the same year, it sold ...
```
- One `## vo` section, so the whole video is one voice file and the word times are global.
- Numbers are written the way they're spoken in the script ("a hundred and ninety-four billion"). The transcript
  then turns them into digits (`194`). **Shot-list cues use the transcript's tokens** (`"194"`, `"ai"`,
  `"that's"`), so copy them from `build/words.json`.
- Respellings for the TTS go in `build/voice.py` `SAY` (Huang → "Hwong", Nvidia → "En vidia", AI → "A.I.").

## Hook templates (pick one; the myth-bust is the default)
| Template | Line 1 | The turn (the reveal) | Proof beats | Payoff |
|---|---|---|---|---|
| **Myth-bust** (default) | "Everyone thinks <named actor> <common belief>." | "That's actually wrong." | 2–3 numbers that show the real cause | the big real number + "So is <X> still <belief>?" |
| X vs Y | "<A> and <B> look the same. They're not." | "<B> is <N> times bigger." | the two numbers, side by side (`stack` / `bars`) | what it means for the viewer |
| How X really works | "<thing everyone uses> does <surprising thing>." | "Here's the part nobody shows you." | 3 mechanism steps (`cards`, `timeline`) | the one-line rule |
| N numbers | "<N> numbers that explain <topic>." | each number is its own mini reveal | one set per number | the last number is the twist |

The rules for line 1 are the same as story-mode's: name the actor and give a specific detail. No "hey guys", no
agenda. The **thesis is said in the first 5 s** of a Short and the first 20 s of a long video.

## Short shape (25–60 s) — the jensen-myth-v2 beat map
| s | Line | Set | Hit |
|---|---|---|---|
| 0.0 | "Everyone thinks Jensen Huang" | `stage` (bobblehead, podium) | blur-in dolly; letters drop on "JENSEN HUANG" |
| 1.4 | "got rich selling graphics cards to gamers." | `frame` (gilded portrait, GEFORCE ribbon) | rush-in; pull back into the money tunnel on "to" |
| 4.3 | "That's actually **wrong**." | `sign` overlay | **reveal**: drop-down from "That's", boom + WRONG slam on "wrong" |
| 5.8 | "Last year, Nvidia sold sixteen billion dollars of gaming chips." | `turntable` (GPU) | whip-in; $16B counter lands on "billion" |
| 9.6 | "In the same year, it sold a hundred and ninety-four billion…" | `stack` (cash bricks) | 12 bricks stack in time with the number, camera cranes up |
| 14.8 | "That's twelve times more." | `stack` (orbit wide) | the bricks flash 1..12, then the 12× stamp |
| 16.3 | "Today, about ninety-two cents of every dollar…" | `split` ($1 bill) | scan 0→92¢, cut line, the 8% tears off on "comes" |
| 20.4 | "And that's how one man ended up worth nearly…" | `stage` + `phone` | **reveal 2**: drop-down, phone rises, the counter boosts on "two hundred billion" |
| 24.8 | "So, is Nvidia still a gaming company?" | `stage` + `question` | head tilt, "?" wobble, the bed goes `low` |
| 27.6 | "Tell me in the comments." | `comments` overlay | the bed boosts, a comment types itself |

## Long-form shape (5–8 min)
- **Cold open (≤ 30 s):** a complete Short-style myth-bust hook with its own reveal. End it on the question the
  video answers.
- **4–7 chapters** of 150–250 words each, one file each in `build/shotlists/`. Every chapter has:
  - **one reveal sentence**, a short punchy line the bed drops out for, then booms back on its key word ("…and
    that number was **zero**.")
  - 2–4 proof beats, each with a real number and a real prop (`stack`, `bars`, `split`, `cards` with real
    screenshots, `timeline`)
  - a callback to the bobblehead at least once (`stage` with a bob, a tilt or a phone), so the person stays the
    running character
- **Payoff:** the biggest number, said simply. Then the question CTA and the 5 s end card.
- A **laugh or wink beat every 30–45 s** (a bobblehead reaction, an absurd literal prop, a self-aware line). Clean
  humour only (story-mode's banned list applies).

## Line devices that make good pictures
- **Comparisons with a multiplier** ("twelve times more") → `stack` with `mult`.
- **Shares of a whole** ("92 cents of every dollar") → `split`.
- **A running total** ("worth nearly two hundred billion") → the `phone` counter, or a `count` text.
- **Then vs now** → `timeline` or `bars`.
- **A quote or headline** → `cards` with the real screenshot and a highlight on the phrase.
- **One word that carries the turn** ("wrong", "zero", "never") → a `slam` on a `sign`, with `reveal`.

## Corrections and caveats
Say them simply: one short sentence and one number. The nuance goes on screen ("Forbes estimate · Oct 2026" on
the phone, a small label), never into a long spoken qualifier.
