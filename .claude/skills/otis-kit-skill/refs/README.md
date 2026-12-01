# Reference study (2026-11-21): @itsreziee, 3 videos

Tags: **[counted]** measured with `story-mode/study.py` or ffmpeg · **[seen]** read off the 1 fps contact sheets ·
**[page]** from the YouTube page (`transcripts/*.meta.txt`) · **[guess]** not verified.

We learn the *pattern*. Their wallpaper, avatar, meme picks, sign-off clip and wording are theirs; see "Never copy" in `../SKILL.md`.

## Files
- `sheets/<id>-NN.jpg`: 1 frame per second, 30 s per sheet. ids: `top1` (How the Top 1% Actually Use macOS), `browser` (This Mac Browser changes everything), `notch` (The Only macOS Utility App You Ever Need).
- `transcripts/<id>.txt`: YouTube auto captions, timestamped. Known mishearings: "3M" = 3 a.m., "Vorsaic" = Vorssaint, "Drop Pi" = Droppy / droplets.
- `transcripts/<id>.meta.txt`: title, tags, description, chapters.
- `thumbs/<id>.jpg`.
- Source videos: `video_ref/reziee/` (not in the skill).
- Re-run: `.venv/bin/python .claude/skills/story-mode/study.py video_ref/reziee/<folder> --out <dir>` (one folder at a time: every file is called `video.mp4`, so ids collide otherwise).

## The numbers
| | top1 | browser | notch |
|---|---|---|---|
| Views / age at study [page] | 157.7K / 6 d | 52.2K / 1 d | 36.8K / 53 d |
| Length [counted] | 4:23 | 2:49 | 3:41 |
| Words / wpm [counted] | 887 / 192 | 671 / 227 | 820 / 210 |
| Hard cuts per min (scene ≥ 0.3) [counted] | 10.0 | 10.0 | 10.1 |
| Soft cuts per min (≥ 0.15) [counted] | 14.4 | 14.9 | 15.0 |
| Visual changes per min (4 fps diff) [counted] | 27.6 | 33.1 | 25.0 |
| Median shot [counted] | 4.3 s | 4.0 s | 4.3 s |
| Longest near-static run [counted] | 4.0 s | 3.0 s | 6.2 s |
| Loudness, integrated [counted] | −17.7 LUFS | −17.9 LUFS | −12.9 LUFS (clips) |
| Quiet gaps > 0.35 s below −32 dB [counted] | 3 | 1 | 5 |
| Memes / reaction inserts [seen] | 7 | 4 | 9 |
| Chapters [page] | 9 | 9 | 9 |
| Source resolution [page] | 1440p60 | 1440p60 | 2160p60 |

Channel: 2.1K subs, 3 videos. The best video is the broad "how to use the OS" one, not a single-app review.

What the numbers say:
- **The cut rate is identical across all three: 10 hard cuts a minute, a 4 s median shot.** The screen still changes every ~2 s (25–33 changes/min) because the camera keeps moving inside a shot. Motion comes from zooms, not from cutting. Frame-accurate numbers: `MOTION.md`.
- **Nothing sits still longer than ~4 s** (6 s once, during a slow notch reveal).
- **The voice never stops.** At most 5 real pauses in a video, each 1.5–2 s, and each one is a meme clip playing with its own sound. No bed is audible in the spectrogram above the voice [guess: there may be a very low bed; not confirmed by ear]. Real or A.I. voice, checked 2026-11-23 by waveform only: undecided. Toward A.I. or heavy A.I. clean-up: near-identical spectrum on three dates, an unusually bright 8–13 kHz, no stumbles in 11 min. Toward real: 4.4–4.7 semitones of pitch spread (inflated by meme audio; our Mark clone 2.7), fricatives past 19 kHz. Breath detection was inconclusive (it also found none in a known real recording).
- **Fast talk, short videos.** 190–230 wpm, 670–890 words, 2:49–4:23. Ours at ~214 wpm (the pace the user approved) lands on 3–5 min with 650–1,050 words.

## The four stages (every frame is one of these) [seen]
1. **Desktop stage.** Their real desktop wallpaper (a flat cream field with warm concentric arcs rising from the bottom). The app window floats on it at 30–55 % of frame width with a soft shadow and nothing else: no dock, usually no menu bar. Most of the runtime lives here.
2. **Void.** Pure black. Captions, memes, icons, the mascot and keycaps appear here. Used as the breath between demos and for every joke.
3. **Brand gradient.** A dark teal → indigo → magenta diagonal gradient (notch only), used for the app's intro: the app icon centre, the icons of the apps it replaces orbiting it, then flying away.
4. **Blurred frame.** The current recording frozen and gaussian-blurred to mush, darkened slightly; captions or keycaps sit on it. This is how she puts text on screen without leaving the demo.

A dark variant of stage 1 (deep green arcs on near-black) opens and closes `top1`, i.e. she has a light and a dark wallpaper of the same design.

## Shot vocabulary [seen]
| Shot | What happens | Where |
|---|---|---|
| **Float** | Window small on the stage, cursor does the thing | all, constantly |
| **Push-in** | Camera scales 2–4× into one control (a slider, a checkbox, a menu row) so it fills the frame; edges of the stage go out of frame | top1 0:44, 1:09, 2:09; browser 0:56, 1:41 |
| **Tilt** | The window rotates in 3D (perspective, ~10–20°) while moving, then settles flat | top1 0:15–0:17, 0:58 (with an orange tint), 3:12 |
| **Spotlight** | Everything dims to ~25 %, one row keeps full brightness | top1 1:11, 1:42, 2:45; notch 0:57, 1:08, 1:53, 2:08 |
| **Highlighter** | On a web page: the page greys out, one phrase sits in a white rounded box with a glow | browser 0:27–0:37 |
| **Keycaps** | 2–3 rounded dark key tiles with a "+" between them, centred over the blurred frame; in `browser` each key turns solid white on its spoken word (60 fps, 11-23); `top1` also shows a thin cyan outline | top1 1:24, 2:29, 2:59, 3:20, 3:34; browser 1:09, 1:24 |
| **Caption** | 1–4 words, lowercase, bold rounded sans, white, centred, ~5 % of frame height. Words arrive one at a time and drop out below the baseline | every video, ~1 line in 6 |
| **Icon line** | App icons in a row on the void, or an icon swapped into the caption in place of a word ("notch ⟨icon⟩ useful") | browser 0:00, notch 0:44, 2:10 |
| **Icon chain** | Each icon waits on the corner of the last; the camera falls into it | top1 0:29–0:33 |
| **Orbit** | Hero icon centre, 8–10 related icons orbit and spin out | notch 0:22, 0:46 |
| **Mini diagram** | Simple white line art built live: a loop arrow between two phrases, a row of glowing tiles with labels, a laptop + cable + monitor | notch 1:14, 1:21–1:29, 1:45 |
| **Device** | A MacBook render with the recording on its screen, or a top-down keyboard, as an establishing or "press this" shot | browser 0:05; top1 1:58, 2:31 |
| **Wall** | Many copies of one thing filling the frame (20 stacked Finder windows, a wall of YouTube comments, a wall of crash dialogs) | top1 1:35, 3:44; notch 0:38 |
| **Mascot** | The channel avatar drops in with emoji hands and reacts (points, covers eyes, raises hands, makes a heart) | top1 0:22, 1:18, 3:48; browser 0:14, 0:24 |
| **Meme card** | A meme clip at 25–35 % of frame width, centred on the void, 1–3 s, its own sound | see below |
| **Compare** | The other OS shown for a second (a Windows volume mixer, a Windows logo) to frame what the Mac lacks | top1 2:18; notch 1:54 |

Transitions are hard cuts plus zoom-throughs. The blurred frame is the only dissolve. A cut often lands on the window mid-settle (`MOTION.md`).

## Memes and jokes [seen]
| Video | Count | Gap | Longest gap |
|---|---|---|---|
| top1 (4:23) | 7 | ~38 s | ~75 s |
| browser (2:49) | 4 | ~42 s | ~140 s (the whole feature run has none) |
| notch (3:41) | 9 | ~25 s | ~45 s |

Rules that hold across all three:
- **A meme is the punchline of a spoken line, never decoration.** "it takes three business days" → a clip; "Why Apple hides it, I have no idea" → a clip whose burned-in caption says "I HAVE NO IDEA"; "they crash the moment you sneeze" → a wall of crash dialogs.
- **Front-loaded.** 2–3 jokes land in the hook (first 40 s), 1 at the speed-run or pricing turn, 1 at the end. Feature demos in the middle run clean for 30–75 s.
- **Small and centred on black**, 25–35 % of frame width, never full-bleed, never in a corner. 1–3 s. The voice stops for it (these are the only pauses in the audio).
- **Three other forms** beyond the card: (a) *inside the UI* — the demo itself plays meme clips (QuickTime tabs of people laughing to show "tabs work here too"); (b) *into the desktop* — a cutout walks in front of the wallpaper; (c) *the wall*.
- **Self-aware text gags** on the void in the caption font: "I quit OBS :)", "it's called Droppy btw:)", "sorry:)", a muted word ("AI sh*t").
- **The UI recordings carry jokes too:** the search queries typed in demos are jokes ("is 3 hours of sleep enough to function", "how to fix my life", "touch some grass dude"), the text typed in a notes demo is a joke.
- **One running sign-off**: every video ends "See you." and the same 2 s clip. (Theirs. We need our own ending, not this.)

## Script shape [counted from transcripts + chapters]
| Beat | top1 | browser | notch |
|---|---|---|---|
| Hook: personal line + complaint | 0:00–0:18 | 0:00–0:18 | 0:00–0:39 |
| Pivot: "after another 3 a.m. …, I found …" | 0:18 | 0:18 | 0:39 |
| Promise / what it is, with numbers | 0:26–0:33 | 0:26–0:38 | 0:42–0:53 |
| Features, one chapter each | 8 × ~23 s | 8 × ~15 s | 5 × ~20 s (first one 34 s) |
| Speed-run of the rest | — | (last 3 are short) | 2:31–3:13, 5 × 8 s |
| Price / catch | — | in the promise | 3:13–3:32 |
| Verdict, one sentence | 4:17 | 2:39 | 3:32 |
| Sign-off | "See you." | "See you." | "See you." |

- **Hook formula:** a first-person confession ("I've been daily driving macOS for a few months"), then a blunt, slightly unfair generalisation ("Most Mac users have Stockholm syndrome"), then three quick complaints in a row, each 1 sentence. No "in this video". No greeting. No channel name.
- **The pivot line is a series catchphrase** (the 3 a.m. rabbit hole). Same slot, same shape, every video. (Theirs. We write our own.)
- **Promise = spec sheet in one breath**: free, open source, 10 MB, 51 MB of RAM, blocks ads, runs extensions. Numbers, not adjectives.
- **Per-feature beat, 3 parts, 12–25 s:** (1) the annoyance in one sentence, often exaggerated ("it takes about three business days"); (2) the exact path or shortcut, spoken as you'd dictate it ("System Settings, Keyboard, drag Key Repeat all the way to fast"); (3) the payoff in one sentence, with a human image ("now it actually moves like you have places to be").
- **Features are ordered by how often you'd use them**, not by menu order; the single best one goes first.
- **No bridges.** A new feature starts cold with "If you…", "And if you…", "Then there's…", "Coming from Windows…". Chapters carry the structure, not the voice.
- **The speed-run is announced as a joke about the video itself** ("it's taking so long, let's speed run the rest"), then each remaining feature gets one sentence: name, what it is, why you'd want it.
- **Price is stated flat**, with the trial, then one joke.
- **Verdict is one sentence and not a recap.** No "like and subscribe", no question to the comments.
- **Voice:** first person, casual, a Windows switcher's point of view. Mild hyperbole and sarcasm aimed at the vendor ("$4 trillion company, by the way"), never at the viewer. Sentences 8–25 words. Contractions everywhere.

## Packaging [page] + [seen]
**Thumbnails — one family, three layouts:**
| | top1 (157K) | browser | notch |
|---|---|---|---|
| Layout | Hero mark centre, 6 outline cursor/tool glyphs around it, real dock along the bottom | Glass dock pill with 3 icons, a big cursor clicking the middle one | Hero app icon centre, 7 "replaced app" icons linked by dotted lines |
| Text | **none** | 4 words, white | 4 words, last one yellow, + hand-drawn arrow |
| Background | near-black, soft green arcs | dark grid, magenta-violet glow | light grey grid |

Shared grammar: one big glossy 3D-looking object dead centre (40–50 % of height); a fine square grid or soft arcs behind it with one colour glow; real app icons, never screenshots; at most 4 words in a heavy rounded sans; lots of empty space; nothing in the bottom-right corner. The best performer has no text at all and uses the OS's own logo, not an app's.

**Titles:** 40–50 characters. "How the Top 1% Actually Use macOS" (identity + curiosity, no app named) beats "This Mac Browser changes everything!! (Seriously)" and "The Only macOS Utility App You Ever Need!!" (superlative + app category). None names the app.

**Description:** 1–2 sentence summary packed with search phrases → 🔗 links to every app mentioned → ⏱️ timestamps (9 chapters, 2–4 words each, named by feature) → optional keyword lines. **Tags:** 8–20, from broad ("mac", "macOS") to the app's own name and feature searches ("mac per app volume mixer").

## What we take, and what we change
| Their pattern | Ours |
|---|---|
| Recordings float on their own wallpaper | Recordings float on an **Otis stage** of our own design, light and dark |
| Black void for jokes and captions | Same idea, ink `#141210`-family void |
| Lowercase white captions, word by word | Same mechanics, our font, one accent colour allowed per caption |
| Avatar mascot with emoji hands | The **melting-O mark** as the reacting character (squash, tilt, drip); no emoji hands |
| "3 a.m." pivot catchphrase | Our own recurring pivot line (pick at script stage, keep it across videos) |
| "See you." + the same running clip | Our own 2 s sign-off, the same every video |
| Meme cards small on black | Same placement; our own picks, each used once ever per video, standing asset rules |
| 190–230 wpm, expressive; whether it is a real or an A.I. voice is **not determined** (below) | Clone voice at the approved ~214 wpm |
