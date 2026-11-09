# Edit: how a story video looks and sounds

Measured from the reference videos (1 frame per second, every sheet of the three 2026 Fireship videos).
To see any move here, open the matching `refs/sheets/*.jpg`. The file names give the video and the
start time.

## 1. Canvas, colours, fonts

| Token | Value | Use |
|---|---|---|
| canvas | `#0F0D0E` (warm near-black, sampled) | the whole video; never charcoal grey, never a grid |
| cream | `#F7F1D7` | display labels, word cards |
| red | `#EC213F` | second label line, stamps, marker arrows, circles, boxes |
| name-tag yellow | `#F7C12D` | person lower-thirds (black text) |
| highlight on light pages | orange ≈ `#FFA552` / salmon ≈ `#F4A492`, multiply at about 0.6 | the spoken phrase in an article, doc or post |
| sticker green | `#22C55E` | positive stickers ("FREE") |
| display font | **Lilita One** (Google Fonts; a woff2 is in `src/assets/fonts/`), caps, dark stroke 8–12 px + hard shadow 6–8 px | word cards, labels, thumbnails (font match 2026-10-24) |
| aside font | **Pixelify Sans 700** | small asides: "HOW IS THIS REAL", "(again)", "👇 Link below" |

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
  - Reaction-meme cutouts (Fry, Roll Safe, Harold, Gigachad, Pablo…) ride big beside numbers and
    stats, bleeding off an edge (500–750 px), never as small corner stickers. User rule (2026-10-29): use
    cutouts "as much as possible", in every section, but each one at most 2× per video.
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
   **Real filmed footage only** (decision 6 in SKILL.md): no AI-generated, CGI, 3D or cartoon clips.
   Good literal picks (layoffs-2026): a man clearing his desk into a box, an empty office floor, a
   call centre for "chatbots → support", a programmer's hands for "tools → code", a real server hall
   for "data centers", a street crossing for "new jobs, other cities". Often a logo is composited onto it.
8. **Memes**, 3–5 per minute including reaction cutouts, each at most 2× per video, never Pikachu or
   the skeptical kid:
   - **Captioned stills** made for this video by `build/memes.py` (Impact, white with black stroke;
     black text without stroke on white panels) and shown with `mm` (a big centred card). Best when
     the caption pays off a line: distracted boyfriend = COMPANIES / A.I. DATA CENTERS / THE SALARY
     BUDGET; Oprah = "CANVA: YOU GET 6 MONTHS' PAY!"; Pawn Stars = "BEST I CAN DO IS A 'THANK YOU'
     EMAIL"; panik-kalm-panik; always-has-been; is-this-a-pigeon. Clean templates are in
     `src/assets/memes/` and `videos/last-real-programmers-puck/assets/img/memes/` (skip `lrp-*`, which
     have old captions baked in).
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
    - **Our CODE; dark intro** (decision 4): a `qc` shot of `code-intro-dark`, no name tag.
12. **Transitions:**
    - A **hard cut on the word** is the default.
    - A **glitch** cut (`glitch: true` on the shot: RGB bands + jitter, ~0.3 s, silent) at most once or
      twice per video, at a real turn.
    - A page-curl, ripple or iris only rarely, for one special reveal.
    - Cards slide in tilted, labels pop (scale 0.4→1, back-out), stamps slam.
    - Around the intro: a hard cut in and out (the clip has its own fades).
13. **End card** (5 s): the CODE; wordmark + "👇" pixel aside ("Watch next" / "Sources below") on a
    soft blurred gradient. It doubles as the YouTube end-screen area.

## 5. Sound
- **No music bed** in story videos (user, 2026-10-24 Kimi notes).
- **SFX: very little** (user, 2026-11-08). `build/sfx.py` (layoffs-2026) writes one stem per section from
  the shot list: a `pop-soft` when a meme (`gv`/`mm`) or the first label/logo of a shot appears, a
  `swish-soft` when a cutout slides in; volume 0.10–0.12, at most 2 per shot, **≥ 3 s apart** (about
  one every 6 s, peak ≈ −23 dBFS). Nothing on stats, stamps, highlights, word cards, glitches or cuts.
  No bass hits, glitch, tick or error sounds.
- **Quote clips and the CODE; intro** keep their own audio. Fade 80 ms in and out.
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
**Asset rules:** `src/hyperframes/kits/story/rules.py` `check(S, ROOT, extra_banned=())` — ≤ 2 uses per
b-roll/meme/cutout, no banned memes, every `bv` logged in `assets/broll/CREDITS.md` without an AI/CGI tag.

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
| Intro | **`qc`** `{clip: "code-intro-dark"}` (no name) over a `# CLIP code-intro-dark` hole; the old `ident` card type is removed from the kit |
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

**Never built:** logo rain (a logo cloud is `lgs`; logo stamps are `lg`). Build it into the kit when a
video first needs it.

**Representations that worked (layoffs-2026, all existing kit pieces):**
- **Inbox card:** a white `bub` tag "From: HR / Subject: An update on your role" on laptop b-roll; the
  same card returns in the close as a callback.
- **"1 in 5":** five `box` tags with a 120 px 👤, the fifth `box rd`, popping one by one, then the big
  label. Reuse the motif later in another colour (`box yw`) as a visual rhyme.
- **Offer / list stack:** 3–4 `box` / `box gr` cards landing on the words as they're read.
- **Running tally:** `px` rows ("UPS* 30,000") with non-breaking spaces for alignment, a red total
  box, and the caveat in the `src` pill.
- **Org chart:** `dia` CEO → managers → teams; the manager layer `dim`s on "removing layers", dashed
  edges re-link the CEO to teams on "merging", closed teams dim on "closing".
- **Spreadsheet row:** a `box` tag holding a Pixelify table, one row red ("#4,182 DEVELOPER AFFECTED")
  for "a line in a spreadsheet".
- **Open loop:** promise a payoff in the "In this video" line ("where the salary money is going") and
  land it with a captioned meme later.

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
  - For a still: `swift src/tools/cutout.swift in.jpg out.png [x y w h]` (macOS Vision subject lift).
    Crop to the subject first, or Vision keeps background blobs.
- **Quote clips:** `uvx yt-dlp --download-sections "*MM:SS-MM:SS" -f "bv*[height<=1080]+ba" <url>`.
  Keep the source URL and timestamp in facts.md and the channel name on the source pill.
- **The renderer only decodes compile-time videos.** `assemble.py` must emit every `<video>`
  (`bv`, `gv`, `pv`, quote clips) with `data-shot`.
- **Voice:** `build/words.py` uses whisper small.en. A medium.en second pass catches mishears to
  re-roll (vibe/wipe, "GPT four for"). Diff the script against the words json: Qwen sometimes drops a
  sentence ending.
- **Cut counting:** ffmpeg's scene score undercounts dark-on-dark cuts. `study.py` also counts
  motion changes, and the shot list is the ground truth.
- **Credits:** log every photo, meme and clip in `assets/img/CREDITS.md`, and every b-roll clip in
  `assets/broll/CREDITS.md` (`rules.py` refuses a `bv` without its line).
- **Evidence crops** must not show text the script avoids (layoffs-2026: the Innodata line was cropped
  before "in India"; update the `<img>.json` box width and phrase key to match).

## 8. Stock footage and people cutouts (added 2026-10-28, ai-bubble-pop)
- **Hard rules (user, 2026-11-08):** real stock only, never AI-generated / CGI / 3D / cartoon clips
  (`stock.py find` filters those tags, but untagged fakes exist: look at a frame first). Every meme,
  stock clip and cutout at most **2×** per video. **Never** the surprised-Pikachu or the
  third-world-skeptical-kid meme.
- **Stock video, Mixkit first** (real filmed footage, Mixkit Free License, no key):
  - Search: `curl -sL -A "Mozilla/5.0" https://mixkit.co/free-stock-video/<topic-words>/ | grep -oE
    'href="/free-stock-video/[a-z0-9-]+-[0-9]+/"'` (slugs read like titles: "failed-man-cleans-out-desk-
    after-losing-job-5486").
  - Look first: `https://assets.mixkit.co/videos/<id>/<id>-thumb-360-0.jpg` into a contact sheet.
  - Get: `https://assets.mixkit.co/videos/<id>/<id>-1080.mp4` (or `-720`), then trim to 8 s, 1080p
    30 fps, `-an -g 15` into `assets/broll/<name>.mp4`, and add
    `- <name>.mp4: Mixkit <id> (Mixkit Free License, real footage) <url>` to `assets/broll/CREDITS.md`.
  - Topics that worked: laptop-night, office-worker, sad-office, empty-office, fired, unemployed,
    call-center, programmer, data-center, factory-robot, warehouse, delivery-boxes, crowd, street-crowd,
    stock-exchange, email.
  - Skip Mixkit's "emoji reaction" office series (composited).
- **Pixabay second**, `src/tools/stock.py` (key `PIXABAY_API_KEY_VIDEO` in `.env`). `find "<query>"`
  hides hits tagged ai generated / 3d / animation / cartoon / render / cgi and saves a numbered
  thumbnail sheet; `get <id> <out.mp4>` downloads ≤ 1920 wide and logs the credit with its tags.
  Pixabay relevance is weak and many "office at night" clips are AI-generated even when untagged
  (doktorkleinmusic's tired-man set, G3Remote's office laptop): check a frame of every clip.
- **People cutouts: Wikimedia Commons**, CC BY / CC BY-SA / public-domain portraits found with the
  Commons API (`generator=search`, `File:` namespace, `prop=imageinfo&iiurlwidth=1400`), then
  `swift src/tools/cutout.swift in.jpg out.png [x y w h]`. Commons rate-limits (429) after ~4 quick
  downloads: sleep 4 s between files and back off. Log artist, licence and page URL in
  `assets/img/people/CREDITS.md`. Drop any cutout with a second person or a stray arm in it.
  Downscale to ≤ 1,100 px tall.
- **Meme cutouts:** imgflip stills from `src/assets/memes/` run through the same `cutout.swift` (crop
  first when the template has a second figure).
- **Logos:** Simple Icons SVGs are black paths, so recolour them (`fill`) for the dark canvas, and keep
  a `-dark` copy for the white `lgs` tiles. Brands missing from Simple Icons come from
  `hyperframes media-use resolve --type logo` (theSVG) or Wikimedia Commons; never redraw a logo.
