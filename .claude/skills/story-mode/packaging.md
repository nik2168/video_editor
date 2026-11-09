# Packaging: title, thumbnail, description

The title and thumbnail are one unit, and they **never say the same words**:
- **The thumbnail states the claim or the answer**, in 2–4 words.
- **The title tells the story or asks the question.**
- The title is also the thesis line spoken inside the first 60 s.

## 1. What the refs did (all 11, in `refs/thumbs/`)

| Title | Thumbnail words | Face / object | Views (× subs) |
|---|---|---|---|
| Every app on Earth is now open source... whether it likes it or not | REVERSE ENGINEER **ANYTHING** | Grant Gustin grave meme, Adobe logo on the tombstone | 6.5M (1.5×) |
| Did OpenAI actually build AGI? GPT-6 Astra first look | AGI **IS HERE*** | Sam Altman (real photo) | 4.2M (1.0×) |
| How programmers flex on each other | how to **FLEX** (as a programmer) | muscle man with a Rust logo + a GitHub contribution graph | 3.0M (0.7×) |
| DHH has gone completely off the rails... | **CODING IS DEAD** (again) | DHH (real photo, huge crop) | 2.3M (0.5×) |
| How to NOT Fail a Technical Interview | TECHNICAL INTERVIEW **SURVIVAL** | Kim Jong Un meme + the collaborator's face swapped in | 2.1M (0.5×) |
| Cheaters are breaking the technical interview... how? | how to **CHEAT** (on a technical interview) | Omni-Man meme + OpenAI and Claude logos | 1.1M (0.25×) |
| NCM: The LLM Killer? | RIP **LLMs?** | McConaughey (True Detective still), faint lab logos | 544K (**9.9×**) |
| OpenCode Got Hacked BADLY ( Explained! ) | OPENCODE **HACKED** | Rami Malek (Mr. Robot still), product logo, matrix bg | 188K (3.4×) |
| The AI skeptics are changing sides... | I'm **TIRED** boss | crying Punisher meme face | 277K (2.0×) |
| Software interviews are getting insane... | **BRUTAL** interviews | Steve Buscemi meme face | 252K (1.8×) |
| Groovy first impressions | Groovy **FIRST LOOK** | retro comic woman | 33K (0.24×, the flop: no story, no stakes) |

## 2. Title formulas
1. **A named subject + a strong verdict + "..."**: "DHH has gone completely off the rails...", "The
   AI skeptics are changing sides...", "Software interviews are getting insane..."
2. **A sweeping claim + a twist tail**: "Every app on Earth is now open source... whether it likes it
   or not"
3. **A doubting question + what it is**: "Did OpenAI actually build AGI? GPT-6 Astra first look",
   "NCM: The LLM Killer?"
4. **A trend + "... how?"**: "Cheaters are breaking the technical interview... how?"
5. **An incident + an intensity word + (Explained!)**: "OpenCode Got Hacked BADLY ( Explained! )"

**Rules:**
- Sentence case (Fireship, Awesome) or Title Case with one caps word (Code Bear).
- 35–60 characters. The named entity sits in the first 3 words.
- At most one CAPS word for emphasis ("NOT", "BADLY").
- Never vague: "first impressions" alone flopped. There needs to be a stake.
- Lint every candidate: `python3 .claude/skills/yt-package/title.py --title "…" --thumb "…"`.
  - **Hard rules:** no title/thumbnail word overlap, and nothing past 60 characters.
  - **Advisory in story mode:** its "mobile" penalty over 40 characters (Fireship's winners run
    34–67), its "no-number" flag (it only sees digits, so a name like "DHH" doesn't count), and
    "shouting" on tokens like "30K".
  - Rank by the formulas above first, then use the score to break ties.
- Write 5 and show the top 3 with their scores.

## 3. Thumbnail spec (measured; see `refs/thumb-spec.png`)
- **1280×720, flat warm black `#242021`.** No gradient, no grid. Code Bear adds very faint logos in
  the background (about 8% opacity).
- **Text block (left ~55%)**: 1–4 words in caps, in **Lilita One**.
  - Line A is cream `#F7F1D7`, line B is red `#EC213F`. Either colour can lead ("CODING IS DEAD" is
    all red).
  - Size 170–260 px, a dark outline (`-webkit-text-stroke` 10–12 px `#0d0b0b`, `paint-order: stroke
    fill`) and a hard shadow (8 px 8 px, no blur).
  - An optional small aside: a Pixelify Sans "(again)", an asterisk "*" after the claim, or a thin
    sans "(on a technical interview)". Pixelify draws its parentheses a bit like braces, as in
    `refs/thumb-spec.png`. That's expected.
  - If a ref already made a thumbnail for the same story, use different words and a different face
    (SKILL.md never-copy list).
- **One big face (right ~45%)**, bleeding off the right and bottom edges and **looking toward the
  text**. In order of preference:
  1. the story's real person: a CC/Commons photo, or an official press or talk still, credited
  2. a meme face (green-screen keyed, see `edit.md` §7)
  3. a movie or TV still face
- **An optional prop meme** carrying the logo: a tombstone with the Adobe logo, logos on meme
  characters.
- **No series badge** (user, 2026-11-07). Older thumbnails' badge is retired.
- **Build:** an HTML page per variant in `src/hyperframes/thumbnails/<slug>/` (load the fonts from
  Google Fonts, or the bare Chrome falls back to serif), then a screenshot with that folder's
  `shot.cjs` (copy from `backup/php2shell/thumbnails/shot.cjs`).
  - Output goes to `output/<slug>/thumbnail-N-<name>.png`.
  - Make **3 variants**: different claim words and/or a different face.
  - Check each one at 320×180, the feed size.
- **Don't reuse a face** from the previous story video. The used faces are logged in memory
  (`story-videos-log`).
- Retired looks are in `.claude/old_skills/story-longform-v1/`: the paper statement card, dark
  Anton, the awesome-coding `ac.css` navy. Don't use them for story videos.

## 4. Description template (Fireship hook + Code Bear substance)
```
<One-line hook in the video's own voice, ending on the question.>
e.g. "A developer rebuilt seven Adobe apps in a month and gave them away... so is every app now open source?"

<Paragraph 1: what happened. Who, when, the key numbers.>
<Paragraph 2: what the video walks through, plus the honest caveat (preprint / their own numbers / still ongoing).>

This video covers:
- <4–6 bullets that read like search questions: "what is X", "why would anyone steal Y", "what to check tonight">

Honesty notes: <one bullet per caveat: "reported, not confirmed", "their own numbers", what a tracker counts, rounded numbers in the voice>

<AI disclosure — ONLY when the narration is NOT the user's own voice clone (e.g. the Mark/Qwen clone, Kokoro, Brian;
 user rule 2026-11-08). Default wording, keep it true to how the video was made:>
AI disclosure: I want to be upfront about how these videos are made. The narration is an AI voice (a text-to-speech model reading my script), not a recording of me. Honestly, my own voice isn't great for narration yet, and I don't have a proper studio setup to record at the quality I want, so for now I use a TTS model, and I pick voices that sound as natural and expressive as possible, so the video is easy and enjoyable to listen to. I also use AI tools to help with research, scripting and editing. I pick every story, check every fact against the sources listed above, and approve every line and every edit. All the stock footage is real (Mixkit and Pixabay), never AI-generated. Thanks for supporting the channel!

Sources:
- <Publisher or person, what it is>: <url>
- ...

#<topic> #<entity>
```
- **Chapters: none by default** (SKILL.md decision 7). Only if the user asks, run `/yt-chapters`.
  YouTube's rules: the first one at 0:00, at least 3, each at least 10 s. Code Bear's chapter titles are specific and curious ("Who can read the silent
  thoughts"). Fireship's "Intro / AI" style is the weak version.
- **Tags:** 10–15 specific tags: the entities, the event, the concept (Code Bear
  uses 15). Fireship's generic `webdev, tutorial` tags don't help a small channel. Use `/yt-seo` for
  the search phrase.
- **Upload kit** (`output/<slug>/<slug>.upload.txt`):
  - title, description, tags, thumbnail path
  - the CC captions SRT, built from `assets/voice/<id>-words.json` plus each section's start offset.
    Write the exporter in the project's `build/` on first use.
  - "altered or synthetic content" left **off**
  - the end screen on the last 5 s
