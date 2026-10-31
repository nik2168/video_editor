# Edit: how a Tech Report looks and sounds

Measured from the reference videos (1 frame per second, every sheet of the three 2026 Fireship videos).
To see any move here, open the matching `refs/sheets/*.jpg`. The file names give the video and the
start time.

## 1. Canvas, colours, fonts

| Token | Value | Use |
|---|---|---|
| canvas | `#0F0D0E` (warm near-black, sampled) | the whole video; never charcoal grey, never a grid |
| cream | `#F7F1D7` | display labels, word cards, ident title |
| red | `#EC213F` | second label line, stamps, marker arrows, circles, boxes, ident underline |
| name-tag yellow | `#F7C12D` | person lower-thirds (black text) |
| highlight on light pages | orange ≈ `#FFA552` / salmon ≈ `#F4A492`, multiply at about 0.6 | the spoken phrase in an article, doc or post |
| sticker green | `#22C55E` | positive stickers ("FREE") |
| display font | **Lilita One** (Google Fonts; a woff2 is in `src/assets/fonts/`), caps, dark stroke 8–12 px + hard shadow 6–8 px | word cards, labels, thumbnails (font match 2026-10-24) |
| aside font | **Pixelify Sans 700** | small asides: "HOW IS THIS REAL", "(again)", "👇 Link below" |
| ident font | Inter 700 (title) + JetBrains Mono (date) | our ident and badge only |

## 2. Pacing (measure with `study.py`)

| Video | Cuts/min (scene ≥ .3) | Changes/min | Median shot | Longest static |
|---|---|---|---|---|
| FS Every app (5:55) | 8.1 | 23.5 | 4.6 s | 5.0 s |
| FS AGI / GPT-6 Astra (7:26) | 13.7 | 31.3 | 2.9 s | 6.5 s |
| FS DHH (6:43) | 9.8 | 25.4 | 3.9 s | 5.8 s |
| FS Cheaters (6:18) | 16.4 | 33.7 | 3.5 s | 5.8 s |
| FS Flex (6:19) | 13.6 | 29.0 | 3.4 s | 7.2 s |
| FS Interview (8:25) | 10.0 | 20.1 | 3.8 s | 17.2 s (live coding) |
| FS AI bubble (5:25, 2026-10-28) | 9.8 | 28.1 | 3.7 s | 12.2 s (a diagram building) |
| Code Bear OpenCode / NCM | 0.1 / 0 | 5.7 / 2.3 | animated | 13 / 9 s |
| Awesome skeptics / interviews | 0.6 / 0.3 | 27.0 / 21.5 | animated | 5 / 11 s |

- **Targets: 20–34 changes/min (something new every 2–3 s) and 8–16 hard cuts/min.**
- **The cold open is the densest minute.** Fireship's first minute runs 11–20 cuts.
- Pace drops in hands-on demos, where a moving screen recording can run up to about 20 s, and in
  sponsor reads (we have none).
- Read a full post on screen for 4–5 s at most, with a highlight moving through it.
- A "change" counts if it's a new asset, a new label, a highlight sweep, a pointer move or a cutout
  entering. A static frame for longer than 6 s is a bug.

## 3. Layout rules
- **Evidence and cards:** centred, 60–90% of the frame width, tilt −3° to 3°, soft drop shadow, on
  the black canvas. Stack 2–3 posts with offsets and different tilts.
- **Full-bleed:** stock footage, meme clips, keynote clips, galaxy or data-centre b-roll.
- **Layers:** at most 3 at once (evidence + cutout + label). One thing is the subject. Everything
  else points at it.
- **Cutouts:** enter from a frame edge (left, right or bottom), cropped by the frame. Fireship's 2026
  cutouts have **no outline**.
  - **A person cutout rides on almost every evidence shot about that person** (AI-bubble ref: Elon
    slides in beside his own post, Satya beside the Microsoft blog, Zuckerberg beside the 8-K). Big:
    500–750 px wide, bleeding off the right or bottom edge, entering on the person's name.
  - **The collage:** 3–5 cutouts of the same person at different sizes and tilts (one upside down)
    land one per phrase for a "this guy keeps saying it" beat (Jensen before his own clip).
  - Reaction-meme cutouts (Fry, Roll Safe, Harold, Gigachad, Pablo…) sit in a corner over numbers and
    stats. User rule (2026-10-29): use cutouts "as much as possible", in every section.
- **Split screen:** evidence on the left and a reaction (stock or meme) on the right, or A vs B with
  app-icon badges along the bottom.

## 4. Shot vocabulary (13 moves)
1. **Word cards** (0.8–1.5 s): cream display caps on the black canvas, with an ellipsis: "LAST
   WEEK…", "JANUARY 2024…", "MEANWHILE…". *Never* "IN TODAY'S VIDEO…" (Fireship's).
2. **Real evidence**: the spine of every video.
   - Sources: product and launch pages, news articles (headline visible), X posts (real crops,
     stacked and tilted), Hacker News threads (orange header), GitHub READMEs with a **zoomed
     star-button pop**, docs, pricing tables, benchmark tables and charts, ToS and legal text, YouTube
     comments, Reddit.
   - The highlight sweeps onto the **exact phrase as it's spoken**.
   - Every crop carries a small source pill.
3. **Pointers:**
   - a 👉 emoji that **moves row by row** as each number is read
   - red marker arrows with a white outline, jumping per item
   - cream hand-drawn curved arrows
   - a red hand-drawn circle, or a red rectangle around a UI area
4. **Labels** (≤ 6 words):
   - Cream display text with a dark stroke ("$69.99 / MONTH"), plus a small red sub-label under it.
   - Red **tilted stamps** for an ironic verdict (our wording).
   - Coloured tilted tags (orange, red, yellow blocks) that pop as a list is read ("REACHABILITY",
     "EXPLOITABILITY", "BLAST RADIUS").
   - Stacked quote lines: a cream box with black text, alternating with red text, line by line.
   - Pixel-font asides.
   - A red asterisk footnote joke at the bottom ("*results may vary").
5. **Logos are nouns.** A logo pops when its product is named.
   - A logo stamped onto a page or footage (the Adobe logo on a smashed monitor).
   - **Raining or falling logos** for "every app".
   - A **logo cloud** that builds as a list is read.
   - Logo + logo = result equations, and wordplay morphs ("Adobe" → "AdobOLETE").
6. **People:**
   - real-photo cutouts peeking in from an edge
   - a **yellow name lower-third** ("GREG BROCKMAN")
   - a circle avatar + name for a small creator
   - **their own clip with audio** for quotes (decision 2: ≤ 8 s, 1–3 per video, source pill on)
7. **Stock footage as a literal illustration** (2–4 s), **full-bleed by default** (`bv`), 4–8 per
   minute, with a big Lilita word overlay ("THREE WEEKS AGO…", "SO… IS IT / POPPING?" with the
   second line red) or logos stamped onto it (`lg`: Microsoft/Google/Amazon/Meta logos landing on a
   farmland aerial = "future data center"). Sourcing in §8.
   Earlier examples: the frustrated man smashing a PC, the angry
   phone call, the excited guy at a laptop, a data centre from the air, a house being demolished.
   Often a logo is composited onto it.
8. **Memes**, 3–5 per minute including reaction cutouts:
   - **Relabelled templates:** Spider-Man pointing labelled with the two product names, the grave
     meme with logos on the tombstone, the bell curve, wojak/soyjak wearing logos, the beach meme with
     OS logos on faces.
   - **Reaction cutouts:** J. Jonah Jameson laughing, Roll Safe, side-eye dog, confused math lady,
     the crying man captioned "RAILS DEVELOPERS".
   - **Movie or TV stills or clips with a caption bar** (silent, ≤ 3 s).
   - **Celebrity joke cutouts:** Stallman hugging a laptop for "open source", Kubrick for
     "cinematic".
   - Memes sit **over** the evidence they react to, or **full-bleed for 1.5–3 s** (`gv {full: true,
     cap}`: this-is-fine = "AI INVESTORS, THIS MONTH:", coffin dance = "200+ AI CLOUD COMPANIES:").
     The AI-bubble ref used full-screen memes as punchlines every 20–30 s. Never on an empty canvas.
9. **Explainers:**
   - icon diagrams with hand arrows (Pr → C / C++)
   - flows made of real images (hex address → folder → engineer photo)
   - parody product boxes
   - a **visual-metaphor series** (verbatim = a Corolla, modified = a tuned car, custom = a cardboard
     car)
   - data races drawn with meme characters as the bars ("HUMANS vs CHEATERS 73%")
   - **Mechanism mode** (Code Bear) for concept-heavy sections, on a dark stage: one glowing number,
     a rebuilt card with a yellow highlight, a timeline ribbon, a flip clock, agenda cards that light
     up per chapter, and source footnotes bottom-right. Our system-design kit already does this look.
   - Awesome's **handwritten annotations** on code ("O(n)", "hash map") and animated
     data-structure diagrams. Replays peak on these.
9b. **Build-up diagram (`dia`)** for any money or data flow: boxes pop on the phrase that names
    them, labelled arrows draw in, "$" coins travel along an edge, older parts dim, a dashed ring
    closes the loop, and later the diagram returns whole so one edge can snap red ("the third one
    started to crack"). A cutout or meme can pop over it. It's the one shot allowed to run 10–15 s,
    because it keeps moving (the ref's 45 s Nvidia → company → Wall Street build).
10. **Screen recordings:** the real tool in use (terminal setup, the app, a coding agent), with an
    app-icon badge in a corner, zoom/pan to the part being discussed, red box + 👉. Keystroke demos
    get a hand arrow per key ("d", "di").
11. **Structure cards:**
    - **Numbered list cards:** a red square with the number, plus a cream title ("1 · KEYBOARD
      SKILLS").
    - **Day cards:** a cream box with black caps, plus the date in brackets ("TUESDAY (SEP 1ST)").
    - **Our calm ident card** (decision 4, `refs/ident-spec.png`).
12. **Transitions:**
    - A **hard cut on the word** is the default.
    - A **glitch** cut (`glitch: true` on the shot: RGB bands + jitter, ~0.3 s, `glitch.mp3`) at a
      section change or a turn ("Then…", a new filing). 1–2 per section.
    - A page-curl, ripple or iris only rarely, for one special reveal.
    - Cards slide in tilted, labels pop (scale 0.4→1, back-out), stamps slam.
    - Around the ident: a soft fade in and out (our calm moment, the one non-hard cut).
13. **End card** (5 s): the series wordmark + "👇" pixel aside ("Watch next" / "Sources below") on a
    soft blurred gradient. It doubles as the YouTube end-screen area.

## 5. Sound
- **Music bed** under the whole voiceover at a low level, with a **swell or sting at chapter
  changes** (Code Bear's `[music]` marks sit exactly on section breaks). It dips for the ident chime
  and ducks about −12 dB under quote clips. Our tracks are in `src/assets/music`, wired by
  `build/music.py`.
- **SFX** (`src/assets/sfx`, mixed by `build/sfx.py` from `<!--@SFX -->` cues):
  - **Hard cuts are silent.** A whoosh plays only on `date`/`chap` cards or on a shot marked `"sw"`
    (the story-mode rule in the kimi-k3-1-pro `build/sfx.py`).
  - pop-hi / pop-lo on labels and stickers
  - `glitch` on glitch cuts, `pop-lo` on logo stamps, `swish-soft` on cutout slide-ins and diagram
    arrows, `pop-soft` on diagram boxes, `error` on a snapping edge (all added by `build/sfx.py`)
  - a tick on counters
  - `chime.mp3` for the ident only
- **Quote clips** keep their own audio. Fade 80 ms in and out.
- **Master −14 LUFS.** Fireship's files sit at −21 to −25 LUFS, but YouTube normalises playback, so
  our standard holds.

## 6. Story kit map (rebuilt 2026-10-27: `src/hyperframes/kits/story/story.{css,js}`)
**Renderer:** story-mode sections are built **only** from `STORY` shot lists. The shared renderer is
`src/hyperframes/kits/story/story.js` + `story.css` (base look C recovered from the php2shell backup, plus the `sm` pieces
below); `build/assemble.py` inlines both. The header comment of story.js lists every type and option.

**Shot-list format.** `build/shotlists/<id>.json` = `[[cue, type, {opts}], ...]`.
- `cue` is `0` for the first shot, then the **spoken phrase** where the shot starts. It's resolved
  from `assets/voice/<id>-words.json`. Nested `"at"` values are phrases too.
- `type` is a story.js type. `opts` are its options plus the extras (`tags`, `stk`, `ring`, `xx`,
  `co`, `push`, `src`, `bv`, `gv`, `pv`).
- An example row from php2shell:
  `["Out of all", "ev", {"img": "ev-w3", "w": 1600, "focus": "69.3%", "push": [1, 1.14], "hl": [{"p": "69.3%", "at": "70"}], "src": "W3Techs · server-side languages · <b>22 Oct 2026</b>"}]`
- Plan at 2–3 s per row. 20–30 rows per spoken minute is normal.

**Logos:**
- Use the `media-use` skill (`resolve` a brand logo), or the company's press kit / Simple Icons SVG.
- Save them to the project's `assets/logos/`, with the source in `assets/img/CREDITS.md`.

**Story mode on:** the stage gets class **`sm`** (black `#0F0D0E`, no running captions, `cap` is
skipped inside `mm`/`pv`/`flow`, hard cuts, plain cutouts by default). Copy
`src/assets/fonts/{LilitaOne-latin,PixelifySans-700-latin}.woff2` to the project's `assets/fonts/`.
These pieces were built by the kimi-k3-1-pro session on 2026-10-24.

| Move | Kit piece (story mode) |
|---|---|
| Evidence crop + phrase highlight | `ev` (`capture.cjs` with `HL=` writes the phrase boxes; `focus` zooms; the highlight is orange `#FFA552`) |
| Post card | `tw` (prefer a real crop via `ev`) |
| Photo / meme card | `pc`, `mm` (centred meme beat) |
| Silent meme clip card | `gv` (`assets/gif/*.mp4`, ≤ 3 s) |
| Full-frame footage | `pv` `["clip", in]` (credit pill, `data-media-start`) and `bv` (muted b-roll) |
| Meme / person cutout from an edge | `co` extra (`plain` is the default in `sm`; `plain: false` adds the white outline) |
| Marker arrow | `arw` extra `[{x, y, w, rot, cls, at}]` (red with a white outline; `cls: "c"` = cream) |
| Moving 👉 | `pt` extra `{e, steps: [{x, y, at}]}` |
| Labels | `tags` with `cls`: `lab` (cream display; `lab s` smaller, `lab r` red), `stamp` (red bordered), `px` (pixel aside), `cr` / `rd` / `gr` (cream / red / green boxes). The default tag = the yellow `#F7C12D` **name tag** |
| Word card | `tags` `lab` centred on an otherwise empty shot (or `date` with only `b`) |
| Day card | `date` (cream box + date line in `sm`) |
| Numbered card | `chap` (red number + cream title in `sm`) |
| Big number | `stat` (Lilita One; `r` red, `y` yellow) |
| Ident | type **`ident`** `{date, title}`: typed title, red underline, date, soft fade. In the kimi-k3-1-pro project, `sfx.py` adds `chime.mp3` and `music.py` dips the bed to 25% |
| Icon diagram | `flow` |
| Red circle / ✕ | `ring` / `xx` extras |
| Camera push | `push` |
| Quote clip with audio | type **`qc`** `{clip, name, role, q, punch}`: `assets/clips/<clip>.mp4` full frame, yellow name tag, their verbatim line on a scrim, a hard punch-in at `punch` s. `voice.py` leaves a silent hole for it from a `# CLIP <name>` script line |
| Several crops at once | type **`evs`** `{items: [ev opts + at]}` |
| Our own data chart | type **`ych`** `{items: [{y, v, p}], max, partAt, pvals, dim, suffix}`: one bar per year, red part `p` grows in at `partAt` |
| Logo tiles + counts | type **`lgs`** `{items: [{img, n, lab, at}]}` (red count chip; `n: 0` greys it) |
| Job-description card | type **`jd`** `{title, lines: [{x, strikeAt, nx, nxAt}]}` |
| Labels / cutouts / pointer / arrows | `tags` cls `lab` · `stamp` · `px` · `ntag` · `box` (`rd`/`gr`/`yw`) · `bub`; `co` cutouts from an edge; `pt` pointer (any emoji, `size`); `arw` |
| Word card / empty base / end card | type `word {b}`; type `blank` (extras only); type `end {p}` |
| Money / data-flow diagram | type **`dia`** `{nodes:[{id, label, sub, x, y, w, h, c, e, at}], edges:[{a, b, label, at, c, dash, off, side}], dim:[{ids, at, undo}], coins:[{edge, at, n}], loop:{at, x, y, r}, snap:[{edge, at}]}`; colours `grn pur cyn org red gry ink`; edge id `"a>b"`; `at: 0` everywhere = the finished diagram for a callback |
| Logo stamped on footage or a card | extra **`lg`** `[{img, x, y, w, rot, at, out}]` (slams in) |
| Glitch cut | shot option **`glitch: true`** (or `{dur}`) |

`cap` (word captions) is **retired** in story mode.

**Never built** (add them to the rebuilt renderer when a video first needs one, then update this table):
- **logo rain** (a logo cloud is `lgs`; logo stamps are `lg`; the glitch cut is built, 2026-10-28)
- (built 2026-10-27: the quote clip with audio is `qc`; story videos have no music bed, so no duck cue)

## 7. Build notes (carried over from earlier story builds)
- **Evidence captures** (`build/capture.cjs`, driven by `build/captures.sh`):
  - `LIGHT=1` keeps light pages, and a normal user agent gets past sites that block headless Chrome
    (BLS).
  - Fixed and sticky overlays (cookie banners) are hidden.
  - Selector `*` picks the smallest element holding the needle, and `UP=n` climbs n parents.
  - `HL="a|b"` writes phrase boxes to `<img>.json`.
  - For dense pages (arXiv), capture **narrow** (`V[name]=700` in captures.sh, the `VW` env in
    capture.cjs) and show it about 1,800 px wide. A wide paragraph zoomed in pushes its line ends
    off-frame.
  - Pages that can't be captured (interactive, blocked) are redrawn with a source label.
  - The kimi-k3-1-pro copy of `capture.cjs` adds environment options:
    - `HIDE` (selectors to hide)
    - `CSS` (inject a stylesheet)
    - `KEEP=1` (don't hide headers or sticky elements)
    - `SETTLE` (ms to wait after scrolling, for smooth-scroll pages)

    It matches text against visible elements only. Copy that version.
- **Terminal shots:** tmux `capture-pane -e`, then `build/ansi.py`. `--drop` removes private rows,
  and ansi.py strips OSC-8 hyperlinks (they leaked the private path once). Check every capture.
- **Big filings (SEC S-1, 10-Q):** EDGAR blocks curl, so save the page once with a headless page
  (`build/probe.cjs <url> --save build/pages/x.htm`, or `--raw` for its images) and capture from
  `file://`. `capture.cjs` matches on `textContent` with whitespace folded (filings use `&nbsp;`, and
  Chrome drops offscreen text from `innerText` on huge pages) and skips zero-height nodes. Each match
  is a whole filing page: show it ~1,800 px wide with `focus` on the phrase. Text inside images
  (a founders' letter) is cropped by hand with a hand-written `<img>.json` box.
- **Stock b-roll:** see §8.
- **Meme library:**
  - `src/assets/memes/` (`INDEX.md` lists each still by when it fits).
  - Video memes come from `src/tools/fetch_video_memes.py`: pinned GIPHY ids, `--search <query>` makes
    a contact sheet, the key is `GIPHY_API_KEY` in `.env`. Retry with a sleep on timeouts. Output
    goes to `src/assets/memes/video/` with INDEX and CREDITS.
- **Green-screen faces and cutouts:**
  - `uvx yt-dlp "ytsearch:<face> meme green screen"`, then ffmpeg
    `chromakey=0x00ff00:0.16:0.06,despill=green`, then a PIL bbox trim.
  - For a still: macOS Vision subject lift (the old `cutout.swift` was deleted 2026-10-25; rewrite it,
    ~20 lines with `VNGenerateForegroundInstanceMaskRequest`). Crop to the subject first, or Vision keeps background blobs.
- **Quote clips:** `uvx yt-dlp --download-sections "*MM:SS-MM:SS" -f "bv*[height<=1080]+ba" <url>`.
  Keep the source URL and timestamp in facts.md and the channel name on the source pill.
- **The renderer only decodes compile-time videos.** `assemble.py` must emit every `<video>`
  (`bv`, `gv`, `pv`, quote clips) with `data-shot`.
- **Voice:**
  - `build/pro.py` runs ONE `voice-clean --pro` pass over all sections joined, then splits them
    back at −16 LUFS.
  - `build/words.py` uses whisper small.en. A medium.en second pass catches mishears to re-roll
    (vibe/wipe, "GPT four for").
- **Cut counting:** ffmpeg's scene score undercounts dark-on-dark cuts. `study.py` also counts
  motion changes, and the shot list is the ground truth.
- **Credits:** log every photo, meme and clip in `assets/img/CREDITS.md`.

## 8. Stock footage and people cutouts (added 2026-10-28, ai-bubble-pop)
- **Stock video: Pixabay**, `src/tools/stock.py` (key `PIXABAY_API_KEY_VIDEO` in `.env`; Pexels had
  no key). `find "<query>"` prints hits and saves a numbered thumbnail sheet to look at; `get <id>
  <out.mp4>` downloads ≤ 1920 wide and logs the credit (Pixabay Content License, no attribution
  required). Then trim to 8 s, 1080p, `-g 15` so seeks are cheap, into `assets/broll/<name>.mp4`
  (`bv` reads that folder). Pixabay answers 403 to the default Python user agent.
  - Queries that worked: "party celebration champagne", "farmland aerial", "graphics card"/"computer
    hardware fan", "jenga" (one is on fire), "crypto mining", "businessman worried", "data center
    server", "woman stress desk", "programmer night laptop", "money printing", "soap bubble burst",
    "rocket launch", "man bench lunch". Abstract words ("crash", "bubble pop") return junk.
  - Mixkit is the fallback (`https://assets.mixkit.co/videos/<id>/<id>-720.mp4`).
- **People cutouts: Wikimedia Commons**, CC BY / CC BY-SA / public-domain portraits found with the
  Commons API (`generator=search`, `File:` namespace, `prop=imageinfo&iiurlwidth=1400`), then
  `swift src/tools/cutout.swift in.jpg out.png [x y w h]`. Commons rate-limits (429) after ~4 quick
  downloads: sleep 4 s between files and back off. Log artist, licence and page URL in
  `assets/img/people/CREDITS.md`. Drop any cutout with a second person or a stray arm in it.
  Downscale to ≤ 1,100 px tall.
- **Meme cutouts:** imgflip stills from `src/assets/memes/` run through the same `cutout.swift` (crop
  first when the template has a second figure, e.g. the skeptical kid).
- **Logos:** Simple Icons SVGs are black paths, so recolour them (`fill`) for the dark canvas, and keep
  a `-dark` copy for the white `lgs` tiles. Brands missing from Simple Icons come from
  `hyperframes media-use resolve --type logo` (theSVG) or Wikimedia Commons; never redraw a logo.
