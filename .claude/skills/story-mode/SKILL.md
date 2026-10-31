---
name: story-mode
description: >-
  Make a "The Tech Report" story long-form for Code Nik: 16:9, 6–7.5 min, our own cloned voice. The
  craft comes from a frame-by-frame study of Fireship (the main model), Code Bear and Awesome: a
  named-person cold open, one clear spine, a real asset on a black canvas every 2–3 s, clean wit and
  memes, and Fireship-style thumbnails. The ident and sign-off are our own: calm and explanatory. Use
  for "story video", "story long-form", "Tech Report", "Fireship style", "make it like the refs",
  "story_mode", or any reactive tech-news story (a launch, a hack, a drama, a hot take, "is X dead").
  Not for Shorts, system-design episodes or "Clearly Explained" explainers.
---

# Story mode: The Tech Report

A Tech Report video tells **one true tech story** the way Fireship would structure and edit it, but in
**our** voice: calm, simple, explanatory, with clean wit. Every claim is real and sourced. Every
sentence has something real on screen.

**Read order:**

| File | When to read it |
|---|---|
| this file | always |
| `script.md` | writing the script |
| `edit.md` | shot lists and the build |
| `packaging.md` | title, thumbnail and description |
| `refs/README.md` | the numbers behind every rule and the per-video lessons |
| `refs/sheets/*.jpg` | to see a move |
| `refs/transcripts/*.txt` | to hear the rhythm |

The 11 source videos (mp4, thumbnail, info.json) are in `reference_folder/story_refs/`.

## The decisions (user, 2026-10-24). Don't re-ask these.
1. **Humor: clean Fireship wit.**
   - A laugh beat every 15–25 s: analogy, self-roast, ironic label, our own running gag,
     fake-precise number, an absurd literal visual.
   - **Never** drug, sex, ethnicity, nationality, disability or insult jokes, and never punch down at
     a private person.
   - Facts stay exact. A joke never bends a number.
2. **Clip audio.**
   - The **subject's own quote clips play with sound**: their keynote, interview or launch video,
     8 s or less, 1–3 per video. Duck the music under them.
   - Meme, TV and movie clips stay **silent and 3 s or less**.
3. **Look: Fireship, with no running captions.**
   - A black canvas (`#0F0D0E`). A real asset changes every 2–3 s. On-screen words are only short
     punch labels.
   - Captions ship as a YouTube CC track (SRT from the words json). The old charcoal +
     word-by-word caption look is retired for story mode.
4. **Our identity: The Tech Report. Calm and explanatory, never Fireship-like.**
   - **Ident** (once, right after the cold open, starting at about 0:45–1:00): the animation builds
     in about 2.5 s, then the card **holds until the spoken ident line ends** (about 5 s in total). A
     soft fade to the quiet canvas. "The Tech Report" types in letter by letter (Inter 700, cream `#F7F1D7`), a thin red
     `#EC213F` underline draws left→right in 0.6 s, the date sits small below in grey mono, and a gentle
     chime plays (`src/assets/sfx/chime.mp3`) while the music dips. See `refs/ident-spec.png`.
   - **Spoken over it:** "Welcome to The Tech Report. Let's slow down and look at what actually
     happened."
   - **Sign-off** (the last line, calling back to the ident): "So that's what actually happened.
     Thanks for watching The Tech Report, and I'll see you in the next one." The user may tweak it;
     keep whatever they approve.
   - **Thumbnail badge:** a small "The Tech Report" wordmark with the same red underline,
     bottom-left. See `refs/thumb-spec.png`.
5. **Scope:** only the ident, the sign-off and the badge are ours. **Thumbnail palette, fonts and
   on-screen label styles follow Fireship** (specs in `packaging.md` and `edit.md`).

## Never copy Fireship's signatures
- "It is <date>, and you're watching…" and "This has been…"
- "In today's video…", both as a line and as an on-screen card. Our promise wording is in `script.md`.
- His running gags and coinages: Horse Tinder/Donker, "trust me bro benchmark", "blazingly fast",
  "TMBBs", "the Stanley Kubrick of…", "Studbase".
- The boxed THE CODE REPORT logo and its glow-in ident.
- His sponsor-pun segues ("…but one thing that does add up is <sponsor>").
- **When a ref already covered the same story**, don't reuse its angle, its thumbnail words, its face
  crop or its meme picks (e.g. DHH → "CODING IS DEAD (again)" with a huge DHH crop). Find what it
  missed.

We copy his **craft**: structure, pacing, real assets, meme timing, packaging logic. We never copy his
**catchphrases**. Our running gags live in `~/.claude/youtube/voice.md` (story-mode section).

## Non-negotiables (channel lessons that still hold)
- **Facts.** Every claim lives in `input/<slug>/facts.md`, tagged [V] (verified at the source URL)
  or [S] (secondary).
  - Show the counterweights: "That's a hint, not proof." "That's their own estimate."
  - A company's benchmark is "their own numbers".
  - Don't say "hacked" without a confirmed break-in.
  - **The ref transcripts are style references, not fact sources.** They contain gags and hyperbole
    ("a room… break down into tears") and disagree on numbers (1,000 vs 1,200).
  - A [S] fact may sit in a draft, but every claim that ships must be checked at the primary source
    (the post, the page, the original talk) before the voice is made. Conflicting numbers become
    "about …" plus the primary source.
  - **Get quote clips from the original upload** (the conference channel, the company's own video).
    Never lift a subject's audio out of another creator's edit, and never put a competitor YouTuber on
    a source pill.
  - Don't guess unnamed specifics (which vendor, which model, which tool). If the sources don't name
    it, the script doesn't either.
- **No invented words for real people.** A real person speaks only through their real post, page or
  clip. No fake subtitles on real footage.
- **Industry-wide framing.** Many companies are peers. Claude is one logo among many unless the
  story is Claude ([[generic-explanations]] in memory).
- **Spoken like a person.** Complete sentences with connectors, no clipped fragment beats
  ([[natural-spoken-scripts]]).
  - Numbers are written as words ("two hundred and eighty one dollars").
  - Acronyms and hard names keep their normal spelling in the script. Their spoken forms go in the
    `SAY` table of `build/voice.py` (AI → "A.I.", API → "A P I", Claude → "Clawd"). Add new ones
    there.
- **Machine safety.** Whisper, Qwen, enhance and renders run **strictly one at a time**, renders
  with `-w 2` at most (8 GB M1).
- **Upload.** The "altered or synthetic content" flag stays **off**.

## Remaking a reference video (user decision 2026-10-28)
When the user asks to "make a video on mostly the same script" as a ref:
- Keep the ref's story beats and order. Every sentence is rewritten in our words; no catchphrases,
  no crude gags, and memes are the same *kind*, not the same picks.
- Fact-check every claim with the primary source before the script, then show the user what was
  wrong and ask before cutting. Approved corrections are **said simply**: one short sentence and one
  number each; the nuance goes on screen (source pill, pixel aside), never into a long spoken
  qualifier.
- Drop the sponsor read. Fill the time with the parts the user picks (a deeper mechanism, "what it
  means for you").
- Check quote-clip dates against the timeline: a clip from after the event moves to where it's true.

## Format at a glance

| Item | Target | Where it comes from |
|---|---|---|
| Length | 6:00–7:30 | Fireship 5:55–8:25, Code Bear 6:33–9:32 |
| Words | 1,150–1,450 (our voice ≈ 186 wpm) | Fireship 203–248 wpm, Code Bear 169–176 |
| Sections | 6–8, each 150–250 words | |
| Cold open | 130–160 narrated words. With any quote clip it stays ≤ 60 s, and the ident starts at 0:45–1:00 | Fireship's ident lands at 0:51–1:10 |
| Laugh beats | one every 15–25 s | Fireship ≈ one every 10–15 s, toned down |
| Visual changes | 20–34 per min (a new thing every 2–3 s) | Fireship, measured |
| Hard cuts | 8–16 per min | Fireship, measured |
| Longest static frame | ≤ 6 s (a moving screen recording may run ≤ 20 s) | Fireship max 5–7 s |
| Memes / reaction cutouts | 3–5 per min, framed **or full-bleed** | Fireship ≈ one every 10–20 s |
| Person cutouts | on almost every evidence shot about a named person, sliding in from an edge | AI-bubble ref; user rule 2026-10-29 |
| Full-bleed stock shots | 4–8 per min, with a word overlay or logo stamp | AI-bubble ref |
| Subject quote clips | 1–3, ≤ 8 s each, with audio | decision 2 |
| Running captions | none (CC track instead) | decision 3 |
| End | sign-off + 5 s end card | |

## Workflow (stop at each GATE for the user)
0. **Read `~/.claude/youtube/voice.md`**, especially the story-mode section and the running-gag
   registry.
1. **Topic and angle.**
   - The story needs a **named actor**, a **specific number or detail** and a **consequence for the
     viewer**.
   - News should be 0–3 days old. **If the user picks an older or already-covered story**, say the
     time honestly ("Last month…"), find the angle the existing videos missed (what changed since, a
     consequence, a hands-on test, the part nobody checked), and never present it as new.
   - **Check the trend:** this week's YouTube results sorted by views, then views ÷ subs for the top
     ones. Copy the outliers' angle words, not their titles.
     ```
     uvx yt-dlp --flat-playlist --print "%(id)s" "https://www.youtube.com/results?search_query=<q>&sp=CAMSBAgDEAE" | head -15 > /tmp/ids
     uvx yt-dlp --skip-download --print "%(view_count)s	%(channel_follower_count)s	%(channel)s	%(title)s" -a /tmp/ids
     ```
2. **`input/<slug>/facts.md`.**
   - Every claim with its URL and a [V]/[S] tag.
   - Quotes copied verbatim.
   - **Clip candidates**: the subject's own lines, with source URL and timestamps.
   - A short list of evidence to capture: posts, pages, tables, charts.
3. **`input/<slug>/script.txt`** (format and grammar in `script.md`). Show the whole script.
   Before showing it, run a `/humanizer` pass over the spoken lines. Keep voice.md rules, running gags and spoken-form respellings (e.g. "A.I."); humanizer fixes phrasing, never facts, `[ON SCREEN]` or timing markers.
   → **GATE: script approved.**
4. **Packaging** (`packaging.md`): 5 titles and 3 thumbnail texts, linted with
   `.claude/skills/yt-package/title.py`. Build the thumbnails after the script is approved.
5. **Project.**
   - Start with `npx hyperframes init src/hyperframes/videos/<slug> --non-interactive`.
   - Copy the newest pipeline, `src/hyperframes/videos/tech-job-2027/build/` (assemble, section, voice with clip holes,
     pro, hole-aware words, sfx, srt, captures.sh, capture.cjs, ansi), then point `voice.py` `SCRIPT` at the new slug.
   - The shared renderer lives in `src/hyperframes/kits/story/` (rebuilt 2026-10-27; `edit.md` §6 lists its types).
     Add new moves there, not in a video's `build/`. Still never built: a glitch cut and logo rain.
   - Media: `src/assets/{music,sfx,memes,fonts,footage}`.
   - Stock video from Pixabay (`src/tools/stock.py`), people cutouts from Wikimedia Commons +
     `src/tools/cutout.swift` (`edit.md` §8).
6. **Voice.**
   - `build/voice.py` (Qwen3-TTS 1.7B Base clone of `src/assets/voices/nikhils-personal-voice.{wav,txt}`;
     point its `SCRIPT` at the new slug), then `build/pro.py` (one clean pass over all sections),
     then `build/words.py` (whisper small.en).
   - Second check with medium.en for mishears. Re-roll bad lines.
   - One heavy job at a time.
7. **Shot lists**, one per section, at `build/shotlists/<id>.json` (format in `edit.md` §6). Then
   `python3 build/section.py <id> build/shotlists/<id>.json`, and `assemble.py` resolves the cues to
   times.
   - Build a **20–30 s style test**: the cold open through the ident.
   - Build missing moves (glitch cut, logo rain) into `src/hyperframes/kits/story/` when a video first needs them.
   - Pacing lesson (tech-job-2027): `study.py` counts full-frame changes only. Split any shot over ~5 s at a spoken
     phrase (zoom-in cut on the same crop, a stat card, b-roll, logo tiles) instead of adding small labels.
   → **GATE: look approved.**
8. **Full build.** `assemble.py`, then `sfx.py`, then `music.py`, then render at `-w 2`, then
   master to −14 LUFS (`src/tools/master-loudness.sh`).
9. **QA.**
   - Run `.venv/bin/python .claude/skills/story-mode/study.py --self output/<slug>/<slug>.mp4`.
     Changes per min and cuts per min must land in the Fireship ranges, or you explain why.
   - Look at its contact sheets next to `refs/sheets/`.
   - Check frame 0, the ident, every quote clip's audio, and that no static hold runs over 6 s.
10. **Upload kit** (`packaging.md`): title, description with sources and chapters (`/yt-chapters`),
    tags, the SRT captions file, the thumbnail, and synthetic flag off.

## Pre-render checklist
1. Line 1 names the actor (a person or a company) and gives a specific detail. Use two short
   sentences rather than one long one. No agenda, no "hey guys".
2. The thesis line (the title's idea) is said out loud in the first 60 s.
3. The ident and sign-off match decision 4 exactly. No Fireship signature anywhere.
4. Every number traces to facts.md, and every quote is verbatim with an on-screen source.
5. The humor check: a laugh beat roughly every 15–25 s, and nothing on the banned list.
6. Every sentence has a real asset on screen. No frame without one for more than 6 s.
7. Highlights, arrows and 👉 land on the exact word as it's spoken.
8. Quote clips have audio at ≤ 8 s with the music ducked. Meme clips are silent at ≤ 3 s.
9. No running captions. Labels are ≤ 6 words. The SRT is exported for CC.
10. `study.py --self` lands in range, the master is −14 LUFS, and the end card runs 5 s.

## Files in this skill
- `script.md`: structure, line devices, humor rules, our-voice sample, and the annotated beat map of
  Fireship's best video.
- `edit.md`: canvas, pacing, the 13-move shot vocabulary, sound, the story-kit map and gaps, and
  build notes.
- `packaging.md`: title formulas, the thumbnail spec (measured colours and fonts), the description
  template, and the faces and cutout toolchain.
- `refs/README.md`: the stats table for all 11 refs, replay peaks, and what each video teaches.
- `refs/transcripts/`: all 12 transcripts. `refs/thumbs/`: all 11 thumbnails. `refs/sheets/`: 22
  curated 30-second frame sheets. `refs/ident-spec.png` and `refs/thumb-spec.png` show our ident and
  thumbnail layout.
- `study.py`: re-runs the whole study on new refs, or runs QA on our render.
