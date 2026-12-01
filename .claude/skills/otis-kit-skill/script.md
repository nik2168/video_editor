# otis: script

Written together with the phrase map (`beats.md`). Evidence for every number here: `refs/README.md` ("Script shape"). Transcripts: `refs/transcripts/`.

## 1. Angle first: offer three
Before writing, give the user three angles for the topic. Each is one line of title + the first two spoken sentences.
Cover these three shapes, because they pull differently:

| Shape | Title pattern | When it wins |
|---|---|---|
| **Identity** | "How the Top 1% Actually Use ⟨OS/app⟩", "You're Using ⟨X⟩ Like a Beginner" | broad tips, settings, shortcuts. The study's best performer by 3–4×. No app named. |
| **One thing** | "This ⟨category⟩ Does What ⟨big name⟩ Won't", "The Only ⟨category⟩ App I Kept" | one app that replaces several, or fixes one famous annoyance |
| **Fix** | "⟨OS⟩ Has Been Doing This Wrong for Years", "Stop ⟨annoying default⟩" | one pain everyone has; the app or setting is the reveal |

Titles: 40–50 characters, no app name, no "review". Say which one you'd pick and why.
**Broad first.** Same channel, 2.1K subscribers: the "how to use the OS" video did 158K in 6 days, the single-app one 37K in 53 days. If the topic is one app, look for the broad video it fits inside, and make the app its last feature.

## 2. Skeleton
Times are for a 4-minute video at ~214 wpm (about 860 words). Scale the feature block for 3 or 5 minutes; the rest stays.

| # | Beat | Time | Words | What it does |
|---|---|---|---|---|
| 1 | **Confession** | 0:00–0:06 | ~20 | First person, one plain fact about you and the thing. No greeting, no channel name, no "in this video". |
| 2 | **Unfair generalisation** | 0:06–0:10 | ~12 | One blunt line that is a bit too strong on purpose. First joke lands here. |
| 3 | **Three complaints** | 0:10–0:20 | ~35 | Three one-sentence annoyances in a row, each a thing the viewer has felt this week. |
| 4 | **Pivot** | 0:20–0:26 | ~18 | Our recurring pivot line (see §4), then "I found ⟨it⟩" or "I figured out ⟨it⟩". |
| 5 | **Promise** | 0:26–0:38 | ~40 | A spec sheet in one breath: price, size on disk, memory, what it replaces. Numbers, not adjectives. For tips videos: the three things we will fix. |
| 6 | **Features** | 0:38–2:50 | ~470 | 6–8 features, 12–25 s each, best one first (§3). |
| 7 | **Speed-run** | 2:50–3:25 | ~120 | Announced as a joke about the video itself, then 4–5 leftovers at one sentence each: name, what it is, why you'd want it. |
| 8 | **Price / catch** | 3:25–3:42 | ~55 | Flat: trial, price, what it can't do. One joke allowed. Skip only if it is free and has no catch (then say so in the promise). |
| 9 | **Verdict** | 3:42–3:52 | ~30 | One sentence. Not a recap. Who should get it. |
| 10 | **Sign-off** | 3:52–3:56 | 2–4 | Our fixed sign-off (§4). No like-and-subscribe, no question. |

Single-app videos use all ten. **Tips videos** (identity shape) drop 7–8 and end with one app as the last "feature", given 30–40 s. **Roundups** treat each app as a feature of 30–45 s and keep the speed-run for the honourable mentions.

## 3. The feature beat (the engine)
Three parts, always in this order:
1. **Annoyance**, one sentence, exaggerated just enough to be funny. *"Hold delete and it waits long enough for you to reconsider the email."*
2. **Exact path**, spoken the way you would dictate it to a friend. *"System Settings, Keyboard, drag Key repeat rate all the way to Fast."* Shortcuts are said key by key: "command, shift, H".
3. **Payoff**, one sentence with a human image, not a feature name. *"Now the cursor moves like it has somewhere to be."*

Rules:
- Order by how often the viewer would use it, not by menu order. The best one is first; the second best is last before the speed-run.
- No bridges between features. Start cold: "If you…", "And if you…", "Then there's…", "Coming from Windows…".
- One feature may run long (30–35 s) if you actually use it daily; say so. The rest stay under 25 s.
- Frame a missing feature against the other OS for one second ("on Windows this is one click") when it is true.
- Every path and shortcut must be in `facts.md`, checked on the installed version.

## 4. Recurring lines (ours, not theirs)
Pick these once with the user on the first Otis video made with this skill, write them at the bottom of this file, and reuse them unchanged.
- **Pivot line:** a short, self-mocking line about how you found the thing. Same slot every video. Candidates to offer: "So I did what I always do and installed things I shouldn't." / "One bad idea later, I found…" / "I went looking, which was a mistake, and found…"
- **Sign-off:** two to four words plus one fixed 2-second visual (the O melting off screen is the default). Candidates: "That's it. Go." / "Okay, bye." / "Try it."

Chosen (user, 2026-11-21, first video `m1-air-2027`): **sign-off "Okay, bye."** with the O melting off screen. Pivot line: _offered three in that script, not yet picked._

Prices are always in **US dollars**: Otis is a worldwide channel, not India-first (user, 11-21).

## 5. Voice rules
- First person, casual, a little impatient. A switcher's eye: you notice what is strange because you came from somewhere else.
- Sarcasm points at the vendor, never at the viewer or at other creators.
- Sentences 8–25 words. Contractions. One idea per sentence. Complete sentences, as a person talks.
- Hyperbole is fine in the annoyance, never in a fact (price, size, what a feature does).
- No "let's dive in", "game changer", "in today's video", "without further ado", "so without wasting time".
- Spoken forms for the clone voice: "A.I.", "mac O.S." only if the voice trips on it; test one line first.
- **Write for the picture.** Prefer nouns, numbers and actions that can be shown over adjectives ("10 megabytes" over "lightweight").
- **Vary the pitch on purpose.** One short sentence after two long ones; a question or an aside every 20–30 s; the punch word last in its sentence.
- **Listen test, before the full voice:** generate three lines once each (the confession, one exact path with a shortcut, one joke). The user listens for flat delivery and tripped words; fix the **text**, never by re-rolling takes. Then one full take.
- Last pass on every script: `/humanizer`.

## 6. Marking the script for the edit
`videos/<slug>/script.txt`, one `## chN` section per chapter (chapters = features, 2–4 words each, 8–10 in total).
- Pictures, captions and moves live in the phrase map (`beats.md`), not in the script.
- `[CAP: words]` after a sentence = those words (at most 5) become a caption. `_word_` = bold serif italic, glowing, for the one word you lean on.
- `[JOKE: what]` = a meme, mascot or text gag lands here; the voice pauses 1.5–2 s if the clip has sound (`memes.md`).
- `[KEYS: cmd + shift + h]` = keycaps.
- `# CONFIRM` on any opinion or claim the user should check.

## 7. Review checklist
- [ ] Words counted (`wc -w`), inside 650–1,050.
- [ ] First 20 s: confession, generalisation, three complaints, no throat-clearing.
- [ ] Promise has at least three numbers.
- [ ] Every feature has all three parts and a path that is in `facts.md`.
- [ ] 2–3 jokes before 0:40, one at the speed-run turn, one near the end; no stretch over 75 s without one.
- [ ] **Filler pass:** read each sentence and ask what the viewer sees, does or laughs at. None of the three: cut it. No bridges, no recap, no sentence that only announces the next one.
- [ ] `beats.py` passes: every phrase has a picture.
- [ ] No sentence recognisable from `refs/transcripts/`.
- [ ] Pivot and sign-off are the chosen recurring lines.
