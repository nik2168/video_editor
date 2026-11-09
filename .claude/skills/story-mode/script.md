# Script: how a story video is written

Everything here is distilled from the 11 transcripts in `refs/transcripts/`. Quotes are real lines,
shown as *ref* examples. **Our** lines follow decision 4 (calm, explanatory) and the never-copy list
in `SKILL.md`.

## 1. The shape (6:00–7:30, 1,150–1,450 words)

| Part | Time | Words | Job |
|---|---|---|---|
| Cold open | 0:00 to the intro | 130–160 (≈ 42–52 s of voice; a quote clip adds its own length, and the whole open stays ≤ 60 s) | the story in one breath, the thesis, the promise |
| Intro | starts 0:45–1:00, 6.4 s | 0 | `# CLIP code-intro-dark` — the CODE; dark intro, nothing spoken over it |
| Pivot | right after | 30–50 | the obvious question and the honest short answer |
| Body | 1:05–5:00 | 650–850 | one spine, 3–5 beats, a twist in the middle |
| Turn | ≈5:00 | 120–180 | "the good news / what this really means"; the insight that makes it worth watching |
| You | ≈5:45 | 80–150 | what the viewer should do or check (Code Bear's best move) |
| Close | last 30 s | 60–90 | callback, one-line wisdom, one comment question, sign-off |

Section ids in `script.txt` follow the build: `s1-cold-open`, `s2-…`, … `s7-…` (6–8 sections). Each
section is 150–250 words.

## 2. The cold open (the most important minute)
Replays peak at frame 0 on every Fireship video that has a heatmap. Viewers rewind the opening
because it's dense.

**Line 1 = the story, with a named actor, a vivid specific detail and a time marker.** Never an
agenda, a greeting or a definition.
- *ref:* "Last week, a developer got so tired of Adobe's predatory business model that he decided to
  rebuild seven of its Creative Cloud apps with Rust… then open-sourced them, and gave them away for
  free."
- *ref:* "At 2 in the morning, Eastern time, on October 17th, someone started using Colin Parsons'
  OpenAI key. It wasn't Colin." (Code Bear. A minute-level human victim, then a 3-word turn.)
- *ref:* "Last week, the legendary developer and creator of Ruby on Rails… walked into the Rails World
  Conference… and made a room of over 1,000 Rails developers break down into tears after telling them
  that writing Rails or any source code by hand is over."
- *ref:* "Here's a sentence written by an AI. However, it is a important to the the the and the. It
  looks broken and it is." (Code Bear. Show a strange artifact first, explain it after.)
- Other openers seen: a fake-authority quote ("The famous American philosopher Smash Mouth once
  said…"), a subverted dramatic line ("The single worst moment of my life was… I wish that were true,
  but…"), and "There are two kinds of people in the world I don't trust." Use these rarely. They're
  louder than our tone.

**Then escalate with 2–4 concrete facts:** the name, the number, how big it got ("pulled more than
3.5 million views", "Same thing, $1,700").
- One jargon pile is allowed if it's followed by a plain translation. *ref:* "We're talking stripped
  ELF, PE, and Mach-O executables, JVM bytecode… In layman's terms, that means…"

**The thesis line is the title's idea, said out loud, inside 60 s.**
- *ref:* "…virtually every app in the world is now open-source, whether it wants to be or not." The
  title was "Every app on Earth is now open source... whether it likes it or not".
- *ref:* "DHH has gone completely off the rails…" The title was the same words.

**An optional personal stake.** *ref:* "And this one's personal for me because Rails was my first
framework…"

**The promise is ONE sentence, ending on the open question. Our wording only.**
- Ours (user's preferred shape, 2026-11-08): "In this video, we'll look at who's cutting, why they say
  they're cutting, and where a lot of that salary money is actually going." Three short parts, the last
  one an **open loop** the video pays off later (with a captioned meme or a reveal).
- Also fine: "So let's figure out whether …" / "So let's see what actually got stolen, and what you can
  check tonight."
- At most 3 clauses, never a numbered agenda, never "In today's video".
- *ref shape:* "…and find out if this is the final nail in the coffin for software as we know it."

**Then the intro** (decision 4): `# CLIP code-intro-dark`, no spoken line.

**Retention moves that worked (layoffs-2026 v2, user: "perfect"):**
- Put the twist early in the reasons section: "Now, you'd probably guess the biggest reason is A.I.
  It's not. The biggest one is boring. It's money."
- Open a section with "But here's the part the headlines miss." when the data cuts against the obvious
  story (companies still hiring while others cut).
- Cut dense number runs that need a lot of setup (a second set of yearly headcounts) instead of
  speeding them up.
- Global framing: the world and named companies, never "let's come home" (SKILL.md decision 8).

## 3. The pivot (straight after the intro)
Ask the question the viewer is thinking, then give the honest short answer.
- *ref:* "So, is it really true that one person plus Claude made the entire Adobe suite obsolete
  overnight? Well, on the surface, yes."
- *ref:* "But is DHH right, or is he just another hype man…?"
- Ours: "So is it really as bad as the posts make it sound? Mostly, yes. But not for the reason most
  people think."

## 4. The body: pick ONE spine
| Spine | Use when | Ref |
|---|---|---|
| **Chronology** | an incident or a launch week | day cards "TUESDAY (SEP 1ST)"; Code Bear "hour by hour", where every post is shown with its UTC time |
| **Ranked list** | "which X still matter", "N ways" | numbered cards: "Let's start with the most vulnerable skill…" → 1 Keyboard skills, 2 Framework skills, then coding |
| **Hands-on test** | a new tool or product | "after trying it out myself, I realized there's one small catch" → a screen-recorded test |
| **Mechanism, through ONE example** | research, a protocol, an attack | Code Bear: "Let's follow one question from it." The whole mechanism rides on one concrete case |

**Every beat runs fact → a name or number → a tag line.** The tag line is either a laugh beat or a
plain-English consequence.
- *ref:* "On verbatim questions, the pass rate was 73% for the cheaters and only 53% on the
  non-cheating control group." (Fact, then numbers. The laugh lives in the visual: Corolla vs tuned car
  vs cardboard car.)

**Explain before you joke.** Say the mechanism plainly, in our teacher voice, then let the visual or
one short line be the wit.
- *ref (Awesome, a perfect plain explanation):* "A semaphore is a simple way to limit how many things
  can run at the same time. Think of it as a counter. You start it with a number like 5…"
- *ref (Code Bear):* "Distillation is when you train a smaller model on the answers of a bigger one.
  You send the big model a huge pile of prompts, save every answer, and use those answers as training
  data."

**The twist in the middle.** Something doesn't fit, or the evidence is weaker than the hype.
- *ref:* "Something doesn't add up here…" (Fireship uses it in nearly every video. We may use the idea
  in other words: "But here's the part that doesn't fit.")
- *ref:* "It's not a clean sweep." / "And it loses some tests." / "Not everyone sees this as good
  news." (Code Bear)
- **Honesty tags are part of the voice:** "That's a hint, not proof." "That cost is their own
  estimate, not an API bill." "So far, they haven't."

## 5. The turn and the "you" part
- *ref:* "Well, the good news in all of this is that writing code… was never that valuable to begin
  with. What's always been far more important is the ability to define a problem, then design a
  system that can solve that problem securely and efficiently."
- **A rhetorical triplet lands the insight.** *ref:* "He wasn't calling us losers because we write
  code by hand. He wasn't calling us losers because we still love Ruby on Rails. He wasn't calling us
  losers because our Horse Tinder app is failing. He was calling us losers because of our pessimism."
  Copy the device, not the words.
- **Utility, the Code Bear way:** "So, what should you do right now?" Give 2–4 concrete habits, each
  tied back to a person from the story. *ref:* "Second, open your provider's billing page and make
  sure your spending limit is actually on… Preston's seventeen hundred dollars came from a key he had
  forgotten."

## 6. The close (last ≈ 30 s)
1. **A callback** to the opening clip, quote or gag. *ref:* the DHH clip "The black pill is for
   losers" plays again. *ref:* "Dax called it a whole new world with AI-powered hacking."
2. **One line of wisdom.** *ref:* "Ultimately, cheating is not a mistake, it's a choice. So, make
   sure to choose wisely." *ref:* "There's never been a better time to be an idiot with an idea."
3. **One comment question**, optional. *ref:* "let me know if you're still writing code by leaving a
   comment on this video."
4. **Our sign-off**, word for word: "So that's what actually happened. Thanks for watching, and
   I'll see you in the next one."

No sponsor, no "like and subscribe", nothing after the sign-off but the 5 s end card.

## 7. Line devices (with real examples)
| Device | Ref example | Notes for us |
|---|---|---|
| Specific number or name over an adjective | "after being hit with Adobe's cancellation fee more than once"; "$281 had gone through it" | always; spell the numbers as words for TTS |
| Jargon → plain | "which is just a fancy way of saying it can find and exploit zero days on its own" | 1–2 per video |
| Simile analogy | "like the Pope showing up on Easter to talk about the benefits of atheism"; "like watching my childhood home get demolished to build a data center" | our best clean laugh |
| Self-roast | "which to an obsolete HTML programmer is all pretty useless"; Awesome: "So this is where I'm usually failing my interviews." | gentle, about ourselves only |
| Understatement turn | "That's awesome, but… I realized there's one small catch." / "Well, at least they used to anyway." | calm-voice friendly |
| Deadpan list, twist on the third item | "Academics like to plagiarize. Investors like to do Ponzi schemes. And chess players…" | keep the third item clean |
| Dry aside | Awesome: "This is considered rational, sensible advice in 2026 by the way." / "Fun times." | perfect for our tone |
| One-word answer, shown on screen | "Well, on the surface, yes." → the word "yes." on screen | |
| Literal visual pun | "a wrapper on top of AWS" → a candy wrapper; "can't count to three in binary" → hands showing 1, 2, 4 | the joke is in the edit |
| Fake-precise number | (his version is the "trust me bro benchmark", which we never use) | invent our own phrasing |
| "You" address | "you, the human being watching this video, can do the same thing" | once in the open, again in the "you" part |
| Running gag | his: Horse Tinder → Donker (never copy) | ours live in voice.md, at most 1 per video |

**Sentence rules.** Use 8–25 words. Contractions are fine. First-person opinion is fine ("I refuse to
believe that, though."). Put the punch in the **last 3–6 words**, and give the punch its own short
sentence so the TTS pauses before it.

## 8. Humor rules (decision 1)
- **Density:** one laugh beat every 15–25 s, about 15–25 per video. About half come from the visual
  (a meme, label or pun) with a plain spoken line under it.
- **Allowed:** analogy, self-roast, ironic label, understatement, dry aside, literal visual pun,
  relabelled meme, our own running gag, fake-precise numbers in our own words.
- **Banned:** drugs, sex or sexuality, ethnicity or nationality, disability or mental illness,
  religion as the butt of the joke, insults, and punching down at private people. Fireship does
  several of these. We don't.
- **Never** put invented words in a real person's mouth (no fake subtitles on real footage). A meme
  caption on a reaction cutout is fine ("RAILS DEVELOPERS" on a crying man).
- **Never** let a joke change a fact, a number or who said what.
- Calm delivery: no stacked one-liners and no shouting labels on every line. A laugh, then back to
  explaining.
- **Running gags are optional.** The registry starts empty. If a script introduces one and the user
  approves the script, add it to the registry in `~/.claude/youtube/voice.md` with the video slug,
  so later videos can call back to it (at most one per video).

## 9. Our voice: a sample (illustrative, facts from Code Bear's OpenCode video)
```
## s1-cold-open  (~55 s)
# ON SCREEN: 2:00 AM flip clock → his tweet (real crop), highlight "have you guys been hacked" → $281 slam
At two in the morning on October seventeenth, someone started spending Colin Parsons' OpenAI key.
It wasn't Colin.
By breakfast, two hundred and eighty one dollars were gone, and his Anthropic key had lost another hundred and sixty eight.
# ON SCREEN: both keys → one app logo (OpenCode)
Both keys had one thing in common. He had only ever pasted them into one app, a coding tool called OpenCode.
So he asked the obvious question in public, and within the hour another developer replied.
Same thing. Seventeen hundred dollars.
# ON SCREEN: meme cutout (reaction), label "$1,700"
That's an expensive way to find out you're not the only one.
# ON SCREEN: OpenCode's post, highlight "distillation attack"
And the strangest part came that evening, when OpenCode gave the attack a name you don't usually hear in a security incident.
They called it distillation.
So let's see what actually got stolen, why anyone wants your API key, and what you can check tonight.
# CLIP (audio, 6.4 s): code-intro-dark (intro/code-intro-dark.mp4)
```
The tone is calm, every sentence complete, one clean laugh beat in the middle, the promise as one
sentence, and the intro exactly as decided.

**Rewriting Fireship energy into ours:**

| Fireship line (ref) | Our version |
|---|---|
| "The software is a nearly unusable pile of vibe-coded horse—" | "And here's the catch. It looks like Premiere, but it doesn't behave like Premiere. Not yet." + a side-by-side glitch clip |
| "It is September 28th, 2026 and you're watching the Code Report." | (nothing spoken: the CODE; intro plays) |
| "…benchmark I just made up. Trust me, bro." | "…which is a great number, as long as you don't ask who measured it." |

## 10. `script.txt` format
```
# <Working title>: script v1 (YYYY-MM-DD). Story long-form.
# 16:9, about 6:30. Own voice (Qwen clone). Facts: only input/<slug>/facts.md.
# SAY (add to build/voice.py): DHH = "D H H"; 37signals = "thirty seven signals"; HEY = "Hey".
## s1-cold-open  (~55 s)
# ON SCREEN: <the assets for the next lines: real crop / meme / label>
<spoken lines, one sentence per line>
# CLIP (audio, 6.5 s): <who>, <original source URL> @ 12:04–12:10: "<their exact words>"
# SFX: <sound> on "<word>"   (optional; only for a beat the edit must not miss)
## s2-<id>  (~60 s)
...
```
- Lines starting with `#` are not spoken.
- Every `# ON SCREEN` note names a **real** asset (which post, page, clip or meme), so the shot list
  can be built straight from it.
- `# CLIP` marks a subject quote that plays with its own audio. Its length counts toward the section
  time, and the next spoken line starts after it.
- `# SFX` notes become `<!--@SFX [[sound, "<phrase>", offset, volume]] -->` cues in the section HTML
  (`build/sfx.py`). A phrase is resolved from the words json: `"word#2"` means the 2nd occurrence,
  `"^word"` means the end of the word.
- **Spelling for TTS:**
  - Numbers are written as words.
  - Acronyms and names keep their normal spelling in the script; their spoken forms go in the `SAY`
    table of `build/voice.py`.
  - A name the TTS can't say well, or one that's awkward to hear several times (DHH), gets its full
    name once and "he" after that.

## 11. Beat maps of the best refs (use them as templates)
**Fireship, "Every app on Earth is now open source…"** (5:55, 6.5M views, the model video)

| t | Script beat | On screen |
|---|---|---|
| 0:00 | Story line: a developer, a motive, 7 apps, Rust, free | "LAST WEEK…" word card → stock man smashing a PC with the Adobe logo on the monitor → Adobe apps page + Rust logo stamp |
| 0:12 | The name + the relatable detail (the cancellation fee) | README + star count pop → circle avatar + name → fee page + angry-phone stock + red arrow + pixel label "HOW IS THIS REAL" |
| 0:25 | "even run on Linux" | red circle on LINUX → beach meme relabelled with OS logos |
| 0:29 | Turn to "you" + the second project | side-eye kid meme → parody O'Reilly cover → README + star pop → stacked tweets → star-history chart |
| 0:43 | The jargon pile | one doc per term, about 1 s each, with confused-meme cutouts |
| 0:58 | **Thesis** (= title) | tweet + raining app logos + a padlock opening |
| 1:03 | **Promise** as a question | stock footage + word card → glitch → the grave meme with logos (= the thumbnail meme) |
| 1:10 | Ident | (theirs; ours is the CODE; dark intro) |
| 1:14 | **Pivot** "is it really true…? on the surface, yes." | article → avatar + mascot "+" → "Adobe" morphs to "AdobOLETE" → the word "yes." |
| 1:26–2:33 | **Hands-on test** → "one small catch" | product site + hand arrow → price label → cutouts → ≈20 s screen recording → split-screen comparison with app icons |
| 2:34 | **Turn** to a bigger idea ("what if I reverse-engineer it myself") | parody product box + cycle arrows |
| 2:49–3:20 | **Mechanism**, plain: source → binary → readable again | icon diagram Pr → C/C++ → old PC + tilted diagram card + hand arrow → tool UI with a red arrow per step → hand-sign pun (1, 2, 4) |
| 3:20–4:13 | **Demo** | terminal setup → Ghidra README → Claude Code screen recording → code scroll + meme cutout |
| 4:13–4:57 | **Escalation** to a second product + a running gag | tweets → falling logos → burning-money clip → "wrapper" literal pun → fake app → stamp label |
| 4:57–5:50 | (sponsor, which we skip) | |
| 5:50 | Sign-off | end card |

**Fireship, "DHH has gone completely off the rails…"** (a ranked-list spine)
1. 0:00 "LAST WEEK…" → keynote footage + name label. The claim, then **his clip with audio** ("The
   black pill is for losers.").
2. A simile (the Pope at Easter), a personal stake (the childhood home), the question (right, or a
   hype man?), the promise.
3. Ident at 1:06.
4. Numbered cards. **1 KEYBOARD SKILLS** (1:12), **2 FRAMEWORK SKILLS** (2:09), then CODING (3:55).
   Each card runs: past value → what changed → his clip → verdict.
5. Twist at 4:34 ("if coding is dead, why haven't there been mass layoffs…").
6. Turn at 4:43 ("the good news…") → the triplet → the opening clip as a callback → sign-off.

**Code Bear, "OpenCode Got Hacked BADLY (Explained!)"** (a chronology + "you" spine, no jokes, 188K
views on 55K subs)
1. 0:00 the minute-level victim. 0:43 a one-sentence promise.
2. 0:56 what the product is.
3. 1:59 hour by hour, every post on screen with its UTC time.
4. 3:47 why steal keys, the mechanism explained plainly, then the history.
5. A clue ("a hint, not proof") plus a skeptic.
6. 6:22 who pays, as a list of $ amounts. 7:51 what to do: 3 habits, each tied to a victim.
7. 9:01 a callback quote, then "open your provider dashboard tonight".

## 12. Self-check before showing the script
- [ ] Line 1 names an actor and gives a detail. The thesis comes within 60 s. The promise is one
      sentence. The intro clip sits right after the cold open.
- [ ] One spine, and every beat runs fact → name/number → tag.
- [ ] A twist and at least one honesty tag. A "you" section with concrete actions.
- [ ] Laugh beats every 15–25 s, none on the banned list, no Fireship catchphrase.
- [ ] Every number is in facts.md and spelled as words. Every quote is verbatim with a source on
      screen.
- [ ] 1,150–1,450 words. Sections of 150–250 words. Complete natural sentences.
- [ ] The sign-off is word for word, and nothing comes after it.
