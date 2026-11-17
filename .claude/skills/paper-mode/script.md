# Script: how a paper-mode video is written

A paper-mode video is a first-person review of one Mac app (or one macOS feature set): 16:9, 4:30 to
5:30, the user's own cloned voice, no face camera. The shape comes from one reference, broken down in
`refs/README.md`. Read `refs/transcript.srt` for rhythm only. **None of its wording goes into our
script**, and none of its claims count as facts.

Order of work: facts file, then script, then humanizer, then the user approves, then recording
(`capture.md`). Nothing is recorded or voiced before the script is approved.

## 1. Facts file first (`input/<slug>/facts.md`)

Every tool claim is checked against the **installed app on this Mac** before it is scripted. The
README, the website and other people's videos are leads, never proof. Apps in this lane update every
few weeks and tools get renamed, moved or removed.

Write one row per tool you might mention:

| Column | What goes in it |
|---|---|
| Tool | the exact label as it appears in the app's UI |
| Where | menu-bar panel section, or Settings pane and row |
| What it does | one plain sentence, in your own words, after trying it |
| Tried it | yes or no, date, and what happened (the real result, including failures) |
| Built-in way | what macOS offers without the app (a setting, a shortcut, a terminal command) and where exactly it falls short. Test this too. |
| The user's verdict | uses it daily / tried it twice / doesn't need it. **Ask the user. Never invent a verdict.** |
| Proof | which kind of shot can show it (see `capture.md` section 7) |

Also record at the top: app name and how it is pronounced, version tested, macOS version, Mac model,
price and license as shown on the official page, the official download URL, the date, and how long
the user has really used the app. "I've used it for a month" may only be said if it is true. If the
user installed it last week, the line is "I've used it for a week".

Anything not confirmed on the machine is either left out or said as a claim with its owner ("the
developer says").

## 2. The skeleton (11 parts)

Targets are for a 5:00 video at our voice's pace (section 8). The reference column shows what the
reference spent, measured from its transcript.

| # | Part | Target time | Words | Reference (time, words) | Job |
|---|---|---|---|---|---|
| 1 | Hook | 0:00 to 0:22 | 60 to 70 | 0:00 to 0:24, 102 | the claim, what the app is in one sentence, two selling facts, how long you've used it |
| 2 | Deep tool 1: the one you use most | 0:22 to 1:00 | 100 to 115 | 0:24 to 1:00, 149 | full annoyance, built-in way fails, fix (section 4) |
| 3 | Deep tool 2: the thing another OS already has | 1:00 to 1:25 | 65 to 75 | 1:00 to 1:23, 88 | "there it exists, here it doesn't", then your real use for it |
| 4 | Deep tool 3: the rant | 1:25 to 2:05 | 100 to 115 | 1:23 to 2:02, 134 | the strongest complaint about macOS itself, then the fix |
| 5 | A pair of better-than-built-in tools | 2:05 to 2:28 | 60 to 70 | 2:02 to 2:24, 87 | two related tools, one concrete win each |
| 6 | The surprise | 2:28 to 2:52 | 65 to 75 | 2:24 to 2:50, 103 | a tool you didn't expect to use and now use without thinking |
| 7 | The habit fix | 2:52 to 3:12 | 50 to 60 | 2:50 to 3:10, 77 | a small behaviour change, with a fair nod to the OS that does it better |
| 8 | Dashboard sweep | 3:12 to 3:40 | 75 to 85 | 3:10 to 3:41, 114 | the informational parts (stats, panels, toggles) as one quick tour |
| 9 | Lightning round | 3:40 to 4:20 | 105 to 120 | 3:41 to 4:24, 146 | 4 to 6 tools, one or two sentences each, honest verdicts (section 5) |
| 10 | The one thing it lacks | 4:20 to 4:45 | 65 to 75 | 4:24 to 4:51, 98 | what you still miss, and the nearest thing the app offers (section 6) |
| 11 | Verdict and CTA | 4:45 to 5:00 | 35 to 45 | 4:51 to 5:04, 50 | what it replaced, who should try it, the price, one ask (section 7) |

Total: **780 to 900 words** for 4:35 to 5:20.

**The reference speaks much faster than we do.** It fits about 1,150 words into 5:04, close to 225
words a minute, and covers about 22 tools. At our 170 to 175 we get roughly three quarters of that.
So **cut tools, don't speed up**: 3 deep tools, 4 medium ones (parts 5 to 7), one sweep and a
lightning round of 4 to 6. Around 14 to 16 tools in total is the ceiling.

Parts 3 to 8 are slots, not a fixed order. Fill each with whichever of the app's tools fits the job.
Drop a slot if the app has nothing true to put in it. The order rule that matters: **strongest
personal use first, weakest tools in the lightning round, the complaint second to last.**

`input/<slug>/script.txt` is **one section**, `## vo`, because the kit voices the whole video as one
file. Mark the parts with comment lines: `# CHAPTER 01 hook`, `# CHAPTER 02 <tool>` and so on to
`# CHAPTER 11 verdict`. The shot lists use the same numbers (`build/shotlists/01-hook.json`).

## 3. The hook (first 22 s)

The hook does five things in order: makes the claim, says what kind of app this is in one sentence,
names the app, gives two selling facts, and says how long you've used it. No greeting, no agenda, no
"in today's video". The first sentence is also the first line of the description.

Pick one shape. All of them must be true for this app and this user.

| Shape | Line 1 pattern | Use when |
|---|---|---|
| **A. "The X of Mac"** (the reference's shape) | "I think I found the Mac version of <tool people know from another platform>." | a well-known equivalent exists elsewhere and the audience has heard of it |
| **B. The annoyance, shown** | "Every time I <do ordinary thing>, my Mac <does annoying thing>. A free app fixed it, along with about a dozen other things." | one annoyance is so common it needs no setup |
| **C. Replaced N apps** | "Last month I uninstalled <N> apps from my Mac, because one app does all of their jobs." | the user really did remove apps (name them on screen) |
| **D. The built-in way is not enough** | "macOS already has <feature>. It just can't <the one thing you need>." | the video is about one feature area more than one app |

**Worked example, shape A, how the reference does it** (paraphrased from `refs/transcript.srt`
0:00 to 0:24; study the moves, don't reuse the lines):
1. Claim: he believes he has found the best Mac alternative to a well-known Windows utility pack.
2. One-sentence definition for people who don't know that pack: a set of small utilities that fix
   everyday annoyances, all in one app.
3. The app's name, with a quick joke about how it is not pronounced.
4. Two selling facts: you install only the tools you need, and it costs nothing.
5. Time served: he tried it about a month ago and now has opinions. That line is the promise. It
   tells the viewer the rest is experience, not a feature list.

**Ours, shape A, for an invented app** (a pattern to fill, not a line to ship):
> So I think I found the Mac version of <known tool>. If you haven't used <known tool>, it's a
> collection of small utilities that fix the everyday annoyances the operating system leaves alone.
> On the Mac, the closest thing I've found is called <App>. You only switch on the tools you want,
> and it's free. I've been running it for <true duration>, so here's what I actually use, and what I
> don't.

Rules:
- The app's name is said by 0:12 and shown on its real page or with its real icon.
- If the name is hard to say, the hook may spend one short sentence on it. That also gives the TTS
  respelling a home (note the respelling in `facts.md`).
- The title's idea is spoken inside the hook, in other words than the title.

## 4. A deep tool: annoyance first, then the built-in way fails, then the fix

Parts 2, 3 and 4 each follow this pattern. It is the main reason the reference works: every tool is
introduced as a personal problem, and the feature is the answer.

| Step | What is said | Length | What it needs on screen |
|---|---|---|---|
| 1. The annoyance | a specific situation from the user's own setup, told as "when I do X, Y happens" | 2 to 3 sentences | the physical or on-screen situation (B-roll or a recording of it going wrong) |
| 2. The built-in way fails | what macOS offers, named exactly, and the one place it falls short | 1 to 2 sentences | the real setting, shortcut or command, shown failing |
| 3. The fix | "<Tool> fixes that", then exactly which switch does it | 1 to 2 sentences | the row being switched on, live |
| 4. The options | one more sentence on a setting the user actually changed | 1 sentence | a quick look at the options |

Steps 2 and 3 may swap (the reference shows the fix, then explains why the terminal command was not
enough). Step 2 may be replaced by "another OS has this, the Mac doesn't" (part 3). Never skip
step 1.

How the reference fills it for its first tool (paraphrase): his laptop runs closed under an external
monitor and sleeps the moment the charger is unplugged. The app's keep-awake tool has a second switch
for the closed lid, which is the one he leaves on. The built-in terminal command keeps the Mac awake
but his monitor still goes dark when the lid shuts. Then one line on the icon and behaviour options.

**The rant** (part 4) is the same pattern with step 1 stretched: three or four short sentences of
honest irritation aimed at the OS maker, ending on a question, then one beat of silence before the
fix. Keep it fair and specific ("these are two different devices, so why is there one setting?").
No insults. One rant per video.

**A fair nod** (part 7): once per video, say plainly that another OS handles something better. It
makes every other opinion in the video more believable.

## 5. The lightning round

- Announce it in three or four words, then go.
- **4 to 6 tools in about 40 s.** Each gets one sentence on what it does and, for at least half of
  them, a second sentence with the user's verdict.
- **Verdicts are honest and varied.** The reference says outright that he prefers the system's own
  search over the app's, and that he opened one panel only once or twice. Use the verdicts from
  `facts.md`: "I use this one every day", "I've opened it twice", "I still prefer the built-in one",
  "this is only for people who <situation>".
- At least one tool in the round gets a "not for me". A round where everything is great reads as an
  ad.
- End with one sentence admitting there is more in the app that you haven't tried or didn't find
  useful. Don't list those tools.
- Sentences stay complete (section 9). The round is fast because each tool gets few sentences, not
  because the sentences are chopped.

## 6. The one thing it lacks

Second to last, never last. Three moves:
1. Name one feature you genuinely miss, ideally one the equivalent on another platform has.
2. Say why it matters to you in one concrete sentence from your own work.
3. Give the nearest thing the app does offer, and say honestly that it solves only part of the
   problem.

If the user has no real complaint, ask them for the smallest thing that bothers them. If there is
truly nothing, drop the part and give its 25 s to a deep tool. Never invent a flaw.

## 7. Verdict and CTA

Three or four sentences, 12 to 15 s:
1. **What it replaced:** a number and, on screen, the names ("it replaced three apps I used to run").
   Only if true.
2. **Who should try it:** "if the same things about macOS bother you".
3. **The price or license**, said in two or three words.
4. **One sign of life:** how many updates arrived while you used it, if you counted.
5. **One ask.** The reference ends on a quick like-and-subscribe and a goodbye. Ours is one comment
   question tied to the video ("which of these would you switch on first?") and a calm sign-off.
   `~/.claude/youtube/voice.md` bans hype phrasing such as "smash that like". A plain "subscribe if
   this helped" is fine if the user wants it.

Nothing after the sign-off. No recap of the tools.

## 8. Pacing

- **170 to 175 words a minute** in the finished voice. The primary voice (`nikhils-personal-voice`,
  Qwen clone) reaches about 170 with grouped takes of 2 to 3 sentences and no tempo change (measured
  on fable-5-2-short). Check the first section's real duration before voicing the rest.
- An older note (`ref-script-flow`) sets about 155 wpm for Shorts. If the voice sounds rushed at
  170, slow down and cut one lightning-round tool. Never fix length with `atempo` above 1.1.
- Sentences of 8 to 18 words. One idea per clause, so each clause can be one phrase card or one
  screen action.
- The gag card after the rant needs about a second with no words. End the rant on a full stop and
  start a new paragraph: the voice's own pause between takes carries it. Plan no other silences.
- No background music is assumed here. `edit.md` decides.

## 9. Voice rules (user rules, these override the reference)

- **Complete spoken sentences** with connectors (so, but, and since, that way). No clipped fragment
  beats, no rhetorical question-and-answer pairs. A few seconds longer is fine if it sounds like a
  person. (`natural-spoken-scripts`)
- **Name the thing, then one straight line**: what it is, what normally happens, what happens with
  the app, the result. No metaphor openers, no asides. (`ref-script-flow`)
- **Caveats stay off the voice.** A version number, "tested on macOS <n>", "needs an accessibility
  permission": these go on screen or in the description. In the voice a correction is one short
  sentence.
- Plain words in the voice, exact labels on screen. Say "the scroll setting"; show the real row.
- First person singular. The opinions are the user's, confirmed by the user.
- TTS respellings (app name, "A.I.", "macOS" if it is misread) go in the build's voice config, not
  in the script text.
- Clean, dry humour only. One name joke and one gag card are enough.

## 10. The developer angle

The reference speaks as a video editor. We speak as a developer (`macos-lane`): same tools, different
annoyances. For each deep tool, look for the developer version of the problem. Candidates, to be
confirmed with the user, never assumed:

| Tool type | Developer framing |
|---|---|
| Keep awake | a long build, render, model download or test run that dies when the Mac sleeps; compare with the built-in terminal command |
| Per-app volume | a call or a tutorial in the headphones while a build notification or music stays on the speakers |
| Clipboard history, text from screen | copying an error out of a screenshot, a video or a PDF that won't select |
| Window layout, always on top | docs or a preview pinned beside the editor |
| File shelf | dragging assets between Finder, the editor and a browser upload |
| Package manager front end | install and update without leaving the keyboard, and whether the terminal is still quicker |
| Uninstaller, cleaner | SDKs, caches and simulators left behind on a small disk |
| Stats | memory pressure and swap on an 8 GB machine while a local model or a render runs |
| Link cleaner | pasting links into commit messages, issues and docs without tracking parameters |

Rules for the angle:
- When a terminal command is the built-in way, show the real command and its real result. Developers
  check.
- Explain for every Mac user, then add the developer case. Don't write only for developers.
- Don't tie the video to one AI tool unless the app itself is about it.

## 11. Marking phrase cards

Phrase cards show the 2 to 6 words being spoken at that moment, with at most one accent word. The
accent is marked **in the shot list, not in the script**.

- `input/<slug>/script.txt` holds only what is spoken. No asterisks, no stage directions except
  `# CHAPTER` lines and `#` comments.
- In the shot list, a card's text is copied from the script, with the accent word wrapped in
  asterisks: `that I actually use the *most*`.
- One accented word (or one repeated word) per card. Most cards have none.
- Keep the script's punctuation and capitalisation on the card. A card that starts mid-sentence
  starts lowercase.
- Colour follows meaning (how a colour is chosen in the shot list is in `edit.md`):

| Colour | Use for | Seen in the reference on |
|---|---|---|
| red-orange (default) | the problem word, the negation, the surprise, a section title | the words for "modular", "most", "not", "wrong", "now", and the one-word section title |
| blue | directions, numbers, sometimes the app's name | "down", "up", a numeral, the app's name in the verdict |
| green | the good or the specific thing | "toxic" (ironic), "file", the OS name in the last card |

While writing, help the cards: put the word that carries the point at the **end** of its clause, and
keep that clause to 6 words or fewer. Sentences meant for cards are the opinion lines (rant,
verdicts, transitions). Lines that describe a click are covered by the recording, not by a card.

## 12. Last pass and approval

1. Read the script aloud against `facts.md`. Every tool sentence maps to a row. Every "I" sentence
   maps to something the user confirmed.
2. Check the reference transcript once more for accidental echoes. No sentence of ours may match a
   sentence of the reference, including the hook, the rant and the sign-off.
3. Run `/humanizer` on the spoken lines. Keep TTS-friendly spellings and the approved gags.
4. Count words per section against section 2 and give the estimated runtime.
5. Show the user the script with, under each section, the proof it needs (recording, B-roll, still).
   **The user approves the script before any recording, voice or build.** Their edits to verdicts
   win.
