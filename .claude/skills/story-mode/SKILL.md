---
name: story-mode
description: >-
  Make a story long-form for Code Nik: 16:9, 5.5–7.5 min, our own cloned voice. The
  craft comes from a frame-by-frame study of Fireship (the main model), Code Bear and Awesome: a
  named-person cold open, one clear spine, a real asset on a black canvas every 2–3 s, clean wit and
  memes, and Fireship-style thumbnails. Our own CODE; dark intro and a calm sign-off. Use
  for "story video", "story long-form", "Fireship style", "make it like the refs",
  "story_mode", or any reactive tech-news story (a launch, a hack, a drama, a hot take, "is X dead").
  Not for Shorts, system-design episodes or "Clearly Explained" explainers.
---

# Story mode

A story video tells **one true tech story** the way Fireship would structure and edit it, but in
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
     8 s or less, 0–3 per video. **No music bed** in story videos.
   - Meme, TV and movie clips stay **silent and 3 s or less**.
3. **Look: Fireship, with no running captions.**
   - A black canvas (`#0F0D0E`). A real asset changes every 2–3 s. On-screen words are only short
     punch labels.
   - Captions ship as a YouTube CC track (SRT from the words json). The old charcoal +
     word-by-word caption look is retired for story mode.
4. **Our identity: the CODE; dark intro. Calm and explanatory, never Fireship-like.**
   - **No series name anywhere** (user, 2026-11-07): the old series name is retired from scripts,
     screens, thumbnails, tags, playlists and the kit. Don't bring back a spoken ident line.
   - **Intro** (once, right after the cold open, at about 0:45–1:00): `intro/code-intro-dark.mp4` (the CODE; dark intro, 6.4 s, its own score, no flashes).
     In the script it's a `# CLIP code-intro-dark` line (voice.py leaves a 6.4 s hole), and in the
     shot list a `qc` shot with `clip: "code-intro-dark"` and no name tag, audio on.
     Copy the file to the project's `assets/clips/` first.
   - **Sign-off** (the last line): "So that's what actually happened. Thanks for watching, and I'll
     see you in the next one." The user may tweak it; keep whatever they approve.
   - **Thumbnails carry no series badge.**
5. **Scope:** only the intro and the sign-off are ours. **Thumbnail palette, fonts and
   on-screen label styles follow Fireship** (specs in `packaging.md` and `edit.md`).
6. **Asset rules (user, 2026-11-08). Enforced by `src/hyperframes/kits/story/rules.py`; call
   `check(S, ROOT)` in the shot generator.**
   - **Real stock footage only.** Never AI-generated, CGI, 3D, cartoon or green-screen-silhouette
     clips. Mixkit first (filmed footage), Pixabay second (`stock.py find` filters AI tags, but untagged
     fakes exist). Look at a frame of every clip before using it.
   - **Every meme, stock clip and cutout at most 2× per video.**
   - **Never** the surprised-Pikachu or the third-world-skeptical-kid ("boy staring") meme.
   - **SFX: very little.** Soft pops and slide-in swishes only, low, ≥ 3 s apart (`edit.md` §5).
   - **Memes are captioned for this video** (`build/memes.py`, Impact on a clean template). Never
     reuse a template with another video's caption baked in (the `lrp-*` files).
7. **No chapter cards on screen.** The story flows with spoken transitions; section ids are only
   voice/shot batches. YouTube chapter timestamps only if the user asks (layoffs-2026 shipped without).
8. **Global framing.** Talk about the world and name companies. Don't frame a country as "home" or
   build a section around one country unless the user asks (user, 2026-11-08).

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
| Length | 5:30–7:30 (layoffs-2026 v2: 5:34, user "perfect") | Fireship 5:55–8:25, Code Bear 6:33–9:32 |
| Words | 1,150–1,450 (our voice ≈ 186 wpm) | Fireship 203–248 wpm, Code Bear 169–176 |
| Sections | 6–8, each 150–250 words | |
| Cold open | 130–160 narrated words. With any quote clip it stays ≤ 60 s, and the intro starts at 0:45–1:00 | Fireship's ident lands at 0:51–1:10 |
| Laugh beats | one every 15–25 s | Fireship ≈ one every 10–15 s, toned down |
| Visual changes | 20–34 per min (a new thing every 2–3 s) | Fireship, measured |
| Hard cuts | 8–16 per min | Fireship, measured |
| Longest static frame | ≤ 6 s (a moving screen recording may run ≤ 20 s) | Fireship max 5–7 s |
| Memes / reaction cutouts | 3–5 per min, big: full-bleed, centred card or edge-bleeding cutout (never a corner sticker), each ≤ 2× | Fireship ≈ one every 10–20 s |
| Person cutouts | on almost every evidence shot about a named person, sliding in from an edge | AI-bubble ref; user rule 2026-10-29 |
| Full-bleed stock shots | 4–8 per min, with a word overlay or logo stamp | AI-bubble ref |
| Subject quote clips | 0–3, ≤ 8 s each, with audio | decision 2 |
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
   - Copy the newest pipeline, `src/hyperframes/videos/layoffs-2026/build/` (assemble, section, voice with clip holes,
     hole-aware words, sparse sfx, srt, captures.sh, capture.cjs, memes.py, shots_v2.py as the shot-generator template),
     then point `voice.py` `SCRIPT` at the new slug.
   - The shared renderer lives in `src/hyperframes/kits/story/` (`edit.md` §6 lists its types) with `rules.py`.
     Add new moves there, not in a video's `build/`.
   - Media: `src/assets/{sfx,memes,fonts}`; b-roll goes to the project's `assets/broll/` with a CREDITS line.
   - Real stock from Mixkit, then Pixabay (`src/tools/stock.py`); people cutouts from Wikimedia Commons +
     `src/tools/cutout.swift` (`edit.md` §8).
6. **Voice.**
   - `build/voice.py`: Qwen3-TTS 1.7B Base clone of the voice the user picks (latest: the Mark clone
     `src/assets/voices/mark-el-6s`, temp 1.0 / top_p 1.0 / rep 1.5; sha1 cache per sentence, so an edit
     re-voices only the changed sentences). Then `build/words.py` (whisper small.en).
   - Second check with `words.py --model medium.en` for mishears. Re-roll bad lines with `--reroll`.
   - One heavy job at a time.
7. **Shot lists**, written by a generator (`build/shots_v2.py` pattern: helpers + `rules.check`), one JSON per
   section at `build/shotlists/<id>.json` (format in `edit.md` §6). Then
   `python3 build/section.py <id> build/shotlists/<id>.json`, and `assemble.py` resolves the cues to
   times.
   - Build a **20–30 s style test**: the cold open through the intro.
   - Build missing moves into `src/hyperframes/kits/story/` when a video first needs them.
   - **Snapshot every shot** before the full render (`npx hyperframes snapshot --no-end --at <t,…>`, one time
     per shot) and fix overlaps, off-frame labels, black tails after short meme clips (put `bv` behind a `gv`).
   - Pacing lesson (tech-job-2027): `study.py` counts full-frame changes only. Split any shot over ~5 s at a spoken
     phrase (zoom-in cut on the same crop, a stat card, b-roll, logo tiles) instead of adding small labels.
   → **GATE: look approved.**
8. **Full build.** `section.py` per section, `assemble.py`, `sfx.py`, `assemble.py` again, then render at `-w 2`,
   then master to −14 LUFS (`src/tools/master-loudness.sh`), then `srt.py`.
9. **QA.**
   - Run `.venv/bin/python .claude/skills/story-mode/study.py --self output/<slug>/<slug>.mp4`.
     Changes per min and cuts per min must land in the Fireship ranges, or you explain why.
   - Look at its contact sheets next to `refs/sheets/`.
   - Check frame 0, the intro, every quote clip's audio, and that no static hold runs over 6 s.
10. **Upload kit** (`packaging.md`): title, description with sources and honesty notes, tags, the SRT
    captions file, the thumbnail, and synthetic flag off. Chapters only if the user asks (decision 7).

## Pre-render checklist
1. Line 1 names the actor (a person or a company) and gives a specific detail. Use two short
   sentences rather than one long one. No agenda, no "hey guys".
2. The thesis line (the title's idea) is said out loud in the first 60 s.
3. The intro and sign-off match decision 4 exactly; no series name anywhere. No Fireship signature anywhere.
4. Every number traces to facts.md, and every quote is verbatim with an on-screen source.
5. The humor check: a laugh beat roughly every 15–25 s, and nothing on the banned list.
6. Every sentence has a real asset on screen. No frame without one for more than 6 s.
7. Highlights, arrows and 👉 land on the exact word as it's spoken.
8. Quote clips have audio at ≤ 8 s. Meme clips are silent at ≤ 3 s, with b-roll behind any clip shorter than its shot.
9. No running captions. Labels are ≤ 6 words. The SRT is exported for CC.
10. `rules.check` passes: real stock only, ≤ 2 uses per asset, no banned memes. SFX stem is sparse and quiet.
11. `study.py --self` lands in range, the master is −14 LUFS, and the end card runs 5 s.

## Files in this skill
- `script.md`: structure, line devices, humor rules, our-voice sample, and the annotated beat map of
  Fireship's best video.
- `edit.md`: canvas, pacing, the 13-move shot vocabulary, sound, the story-kit map and gaps, and
  build notes.
- `packaging.md`: title formulas, the thumbnail spec (measured colours and fonts), the description
  template, and the faces and cutout toolchain.
- `refs/README.md`: the stats table for all 11 refs, replay peaks, and what each video teaches.
- `refs/transcripts/`: all 12 transcripts. `refs/thumbs/`: all 11 thumbnails. `refs/sheets/`: 22
  curated 30-second frame sheets. `refs/thumb-spec.png` shows the thumbnail layout (ignore its old badge).
- `study.py`: re-runs the whole study on new refs, or runs QA on our render.
