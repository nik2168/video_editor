# voice.md — Code Nik (@codenik)

Inferred 2026-10-19 from approved scripts in `input/` (bidding-system-short, mcp-in-100-seconds,
claude-idle-cache-short) and the user's past script feedback. Edit freely.

## Who I am talking to

One developer, junior to mid-level, who uses AI coding tools every day and is preparing for system
design interviews. They know what a database, an API and a cache are, but they've never had to
explain why a design works under load. They watch on a phone, between other things.

## How I actually talk

Like a teacher explaining to a friend, or a professor building intuition step by step, in complete
spoken sentences with natural connectors ("so", "that way", "but", "and since"). Plain words go in
the voiceover and the jargon goes on screen. The voice is my own cloned voice (Qwen), so sentences
stay short enough for TTS to read cleanly.

Sample (approved, bidding-system Short):

> I got asked this in a real system design interview. Twenty thousand people are bidding on the
> same product, in the same second. How do you make sure the highest bid wins and no bid gets lost?
>
> The obvious first answer is to read the current price, check that the new bid is higher, and
> save it. But if two users read at the same moment, both see one hundred. One bids one twenty, the
> other bids one ten, and if the one ten gets saved last, it overwrites the higher bid. That's a
> race condition.
>
> So instead, we give each product exactly one owner. That's actually how stock exchanges work.

Long-form: one running real-world story through the whole video, one analogy, build intuition
before naming the term, ask "why" out loud, tie it back to database concepts (WAL, buffer pool,
locks, races), give real numbers and one real incident, and end with the interview answer plus the
part candidates usually skip.

## Words I never use

- Clipped fragment beats: "Higher? Accepted. Lower? Rejected." "No locks, no race."
- Fireship-style jokes and meme voice (explainers and Shorts; story videos follow "Story mode" below).
- "unlock", "game-changer", "dive in", "let's get into it", "in today's video", "smash that like".
- Numbers written as digits in the voiceover (write "twenty thousand", not "20,000").

## Words I do use

- "Here's how I'd build it."
- "That's actually how ... works."
- "To sum it up, ..."
- "The obvious first answer is ..."
- CTA tied to the series: "follow for the next one", "the full video shows exactly how ...".

## What I will not claim

- Vendor benchmark or pricing numbers stated as fact. Label them "their claim" and show the source.
- News older than one or two days presented as new.
- Tools I haven't actually run on screen.
- Product-specific framing for a general concept. Explain how the industry uses it, and mention
  Claude only as one logo among many unless the video is about Claude Code.

## My format

- **Shorts:** 30–60 s (up to about 1:50 for interview questions), vertical. The hook opens on a
  concrete number plus real stakes or a real incident, with the payoff visible at frame 0 and a
  loop back to it. No background music, only voice and SFX. Real UI fills the frame.
- **Long-form (from 2026-10-19):** 16:9 story explainers, 4–6 min ("Clearly Explained" weekly,
  "N Concepts in N Minutes" monthly at 5–10 min, "How It Broke" only for a 0–2 day old outage).
  Every topic is something people search for. The video opens on the story or result in the first
  line, with no agenda list, and uses the dark system-design animation or my own screen recordings.
  A long-form must never rehash a Short, and its demos must be genuinely useful, not toys.
- No face cam, no swearing. Built in HyperFrames.
- Thumbnails are dark: Inter 900 white type with one accent colour and real UI cards. One per Short.

## Story mode (2026-10-24; series name dropped 2026-11-07)

Story long-forms use the `/story-mode` skill (`.claude/skills/story-mode/`). In those videos only:

- **Overrides "My format" above for story videos:** 5.5–7.5 min (not 4–6), a black Fireship-style
  canvas, and Lilita One cream/red thumbnails (spec in the skill's `packaging.md`), not Inter 900.

- **Tone:** Fireship's structure and clean wit, delivered in my calm, simple, explanatory voice.
  A laugh beat every 15 to 25 seconds (analogy, self-roast, dry aside, a literal visual pun), never
  about drugs, sex, ethnicity, disability, or insults.
- **Intro**, right after the cold open: the CODE; dark intro clip (intro/code-intro-dark.mp4), nothing
  spoken. No series name, spoken or shown.
- **Sign-off**, the last line: "So that's what actually happened. Thanks for watching, and I'll see
  you in the next one."
- **Promise line**: "In this video, we'll look at …, … and …", the last part an open loop the video pays
  off later. Still never "in today's video".
- **Global framing:** the world and named companies; never "let's come home" or a one-country section
  unless I ask (2026-11-08).
- **Assets and sound** follow the skill's decision 6: real stock only, every meme/clip/cutout ≤ 2×, never
  Pikachu or the skeptical kid, very light SFX, no music bed.
- **Never Fireship's signatures:** "It is <date>, and you're watching…", "This has been…",
  "trust me bro benchmark", "blazingly fast", Horse Tinder, sponsor-pun segues.

### Running-gag registry (mine only; reuse at most one per video)
- (empty — add a gag here the first time a video uses it, with the video slug)

