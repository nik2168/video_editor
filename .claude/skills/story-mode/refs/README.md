# Reference study (2026-10-24)

The source videos are in `reference_folder/story_refs/<Channel>/<date> <title> [<id>]/`, each with
`video.mp4`, `video.jpg` (the thumbnail) and `video.info.json`. They were measured with `../study.py`
(one ffmpeg pass per video):
- **cuts/min**: scene score ≥ 0.3.
- **changes/min**: 4 fps samples differing by > 15/255. This catches animation, labels and pointer
  moves, not just cuts.
- **wpm**: from YouTube's own caption track.
- The replay heatmap comes from info.json (only some videos have one).

## The numbers

| Channel (subs) | Video | Views | × subs | Length | wpm | Cuts/min | Changes/min | Median shot | Longest static |
|---|---|---|---|---|---|---|---|---|---|
| Fireship (4.31M) | Every app on Earth is now open source... | 6.52M | 1.51 | 5:55 | 206 | 8.1 | 23.5 | 4.6 s | 5.0 s |
| Fireship | Did OpenAI actually build AGI? GPT-6 Astra first look | 4.25M | 0.99 | 7:26 | 203 | 13.7 | 31.3 | 2.9 s | 6.5 s |
| Fireship | How programmers flex on each other (2023) | 2.98M | 0.69 | 6:19 | 248 | 13.6 | 29.0 | 3.4 s | 7.2 s |
| Fireship | DHH has gone completely off the rails... | 2.35M | 0.54 | 6:43 | 203 | 9.8 | 25.4 | 3.9 s | 5.8 s |
| Fireship | How to NOT Fail a Technical Interview (2022) | 2.08M | 0.48 | 8:25 | 230 | 10.0 | 20.1 | 3.8 s | 17.2 s |
| Fireship | Cheaters are breaking the technical interview... how? (2024) | 1.07M | 0.25 | 6:18 | 215 | 16.4 | 33.7 | 3.5 s | 5.8 s |
| Code Bear (55K) | NCM: The LLM Killer? | 544K | **9.9** | 6:33 | 169 | 0 | 2.3 | animated | 8.8 s |
| Code Bear | OpenCode Got Hacked BADLY ( Explained! ) | 188K | 3.4 | 9:32 | 176 | 0.1 | 5.7 | animated | 13.0 s |
| Awesome (140K) | The AI skeptics are changing sides... | 277K | 2.0 | 8:26 | 207 | 0.6 | 27.0 | animated | 5.0 s |
| Awesome | Software interviews are getting insane... | 252K | 1.8 | 9:03 | 194 | 0.3 | 21.5 | animated | 11.2 s |
| Awesome | Groovy first impressions | 33K | 0.24 | 8:56 | 191 | 1.2 | 16.5 | animated | 16.2 s |
| Fireship | Did the AI bubble just pop? (2026-10-28, local file `ref_video/`) | n/a | n/a | 5:25 | ~210 | 9.8 | 28.1 | 3.7 s | 12.2 s (diagram build) |
| **Ours (baseline)** | php2shell, old charcoal look (`study.py --self`) | not uploaded | | 4:41 | ≈186 | 7.9 | 16.2 | 5.6 s | 5.8 s |

Our last pre-skill render needs about **+30% visual changes** (16 → 20+ per min) and **shorter shots** (a
5.6 s median → 2–4.5 s) to reach Fireship's range.

## Where viewers replay, and where they leave (heatmaps)
**Peaks:**
- **Frame 0** on every Fireship video with a heatmap (the dense cold open gets rewound).
- **Visual gags**:
  - AGI 1:20–1:25: the Fable/Mythos Spider-Man meme + the real chat-UI joke
  - DHH 0:36: the Pope analogy + YouTube comments
  - DHH 1:29: the vim keystroke demo
  - DHH 2:01–2:09: the IDE survey chart + the bell-curve meme
  - Flex 4:45–4:53: the real tweet reply
  - Interview 4:48 and 6:45: the code-runs joke and the "very nice" meme
- **Diagrams**: Awesome 2:32–2:54, the animated LRU doubly-linked-list explanation (the biggest peak
  in that video); 6:36, the system-design section start.

**Valleys:**
- **Sponsor reads**: Flex 2:14–2:49, DHH 6:08–6:40, AGI's last 20 s.
- **Slow exposition intros**: Awesome 0:16–0:43.
- **List endings that restate**: Cheaters 5:36–5:52, the consequences list.
- **The last 10%**: everywhere.

**Lesson:** put a visual payoff (a gag or a diagram) in every 30 s window, never explain without
something moving, and end fast after the payoff.

## What each video teaches (and which sheets show it)
- **FS "Every app…"** (`sheets/fs-adobe-*`): the model video.
  - Story-line opener, then a jargon pile, then the thesis, then the promise.
  - The hands-on test with "one small catch".
  - The turn to a bigger idea, then the mechanism explained, then a demo, then escalation.
  - Raining logos, a literal "wrapper" pun, wordplay morphs, the grave meme reused as the thumbnail.
- **FS "AGI / GPT-6 Astra"** (`sheets/fs-agi-*`): the **chronology spine** with day cards.
  - An HN/X evidence stack with tilted quote labels.
  - The yellow name lower-third.
  - The 👉 walking down a pricing table, red arrows on a benchmark table, then an independent
    check ("Something doesn't add up").
- **FS "Did the AI bubble just pop?"** (`sheets/fs-bubble-*`, `transcripts/fireship-ai-bubble-pop.txt`),
  remade as our ai-bubble-pop (2026-10-28). It teaches:
  - **Full-bleed stock as the literal picture** of a line: a party for "nothing could go wrong", a
    money printer, a burning Jenga tower, an old man with his head in his hands under "ARE WE /
    COOKED?" (second line red).
  - **Real-person cutouts slide in beside their own evidence** (Elon beside his post, Satya beside the
    Microsoft headline, Zuckerberg beside the stock change) and a **Jensen collage** (four cutouts,
    one upside down).
  - **Full-screen memes as punchlines** (goldfish, tide-pod eater with the CoreWeave logo, a burning
    man, a baboon with cash) and relabelled templates (the trade-offer meme, galaxy brain over an
    S-1 paragraph).
  - **A 45 s build-up diagram** (Nvidia → AI company → Wall Street, labelled arrows, dimming, a
    loop ring, a cutout popping in) that explains the whole money mechanism.
  - Time cards ("THREE WEEKS AGO…", "SUNDAY NIGHT"), glitch cuts at turns, a whip blur between
    filing pages, 👉 and red boxes on tables.
  - **Fact traps:** a third of the claims were stretched or wrong once checked (CoreWeave "worth a
    third", "15% on $52B", "$265B", Mythos and the Haiku tip "in the S-1", "insatiable"). A remake
    re-checks every line (SKILL.md).
- **FS "DHH…" (`sheets/fs-dhh-*`): the **ranked-list spine**.
  - The subject's keynote clips **with audio** used as punchlines and callbacks.
  - Numbered cards, tilted list-word tags, a logo cloud, an evidence + red box + arrow.
- **FS "Cheaters…"** (`sheets/fs-cheat-0400-visual-metaphor.jpg`): a study's three conditions shown
  as a **car metaphor series**, data as meme characters, a date card "JANUARY 2024…".
- **FS "Flex" / "Interview"** (2022–23, `transcripts/`): the made-up-story opener, the list-of-10
  spine, the fully acted mock interview. They show the voice at its fastest (230–248 wpm). Too fast
  and too edgy for us; read them for rhythm only.
- **Code Bear "NCM"** and **"OpenCode"** (`sheets/cb-*`): the closest fit for honest, sourced
  stories.
  - Minute-level victim openers, hour-by-hour timelines, every number sourced, honesty tags, a
    "what to check tonight" section, long Sources lists in the description.
  - Calm, joke-free narration at 170 wpm still gets 3–10× subs.
  - "Mechanism mode" visuals.
  - Thumbnails copy Fireship's.
- **Awesome** (`sheets/aw-*`): first-person dry asides, plain teaching of CS concepts
  (LRU, DAG, semaphores), handwritten annotations, a persistent chapter tag, real-person cutouts on
  a dark canvas. The face-cam parts don't apply to us.

## Files
- `transcripts/`: 11 caption transcripts with `[mm:ss]` line starts, named `<channel>-<topic>.txt`.
  **Read them for style and rhythm, never as facts.**
  - They contain gags, hyperbole and auto-caption errors.
  - Lines marked `>>` are clips of other speakers. Unmarked lines are usually the narrator, but not
    always.
  - Any fact for our video comes from its primary source.
- `thumbs/`: the 11 thumbnails.
- `sheets/`: 22 curated 30-second frame sheets (1 frame/s, timestamp top-left). The name is
  `<channel>-<video>-<start mmss>-<what it shows>.jpg`.
- `ident-spec.png`: our calm Tech Report ident (decision 4). `thumb-spec.png`: our thumbnail layout
  with the badge.

To study new references, download them with yt-dlp into `reference_folder/story_refs/<Channel>/`
(with `--write-info-json --write-thumbnail`), then run:
`.venv/bin/python .claude/skills/story-mode/study.py reference_folder/story_refs/<Channel> --out <dir>`.
Caption URLs expire about 6 h after download.
