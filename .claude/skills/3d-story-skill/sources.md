# Sources: official clips, pages, memes, models, credits

Everything goes into `videos/<slug>/assets/` and gets a row in `videos/<slug>/config/` at the time you fetch it. The
upload credits are built from those rows. M1's are in `videos/m1-air-still-good/config/` (`apple-clips.md`,
`evidence.json`, `memes.md`, `models.md`, `CREDITS.md`). Copy their format.

## Official clips (`assets/clips/`, logged in `config/clips.md`)
- **Only the subject company's own** keynote or event uploads. Re-uploads of a full official keynote are acceptable
  when the company never posted it (M1: WWDC 2005, Macworld 2008). Note that in the row. No creator or reviewer
  footage.
- **Find the words.** Download the auto-subtitles with the video (`uvx yt-dlp --write-auto-subs --sub-langs en
  --skip-download URL`) and search them for the line you need. Take the source seconds from the cue times.
- **Cut** a padded section, then trim:
  `uvx yt-dlp -f "bv*[height<=1080]+ba" --download-sections "*1388-1405" --force-keyframes-at-cuts -o raw.mp4 URL`, then
  `ffmpeg -ss <in> -to <out> -i raw.mp4 -c:v libx264 -crf 16 -r 30 -c:a aac -b:a 192k clip-<name>.mp4`, where
  `<in>`/`<out>` are seconds **inside raw.mp4** (source second − 1388). Log the source seconds, not the raw ones.
- **No official upload?** Search the company's own channel and newsroom first, then a full-length re-upload of the
  keynote. If neither exists, use the company's press photos (`photo`) instead of video. Never use a reviewer's clip.
- **Check the edges by ear and with Whisper.** Run `whisper-cli` on the clip: the first word must be whole, and the
  clip must end after the last word, before the next sentence starts. Auto-sub timing lags by about 0.2 s.
- **Two uses.** A **quote clip** (`# CLIP clip-<name>` in the script) plays with its audio. **Muted event footage**
  (`kind: "event"`) plays under the narration. Both may come from one source file only if their source seconds
  don't overlap. `timing.py` checks ranges only within one file, so when both come from one keynote, log both
  source ranges in `config/clips.md` and compare them there.
- Row (the `clips.md` header from `new.py`): `| file | dur | words | source URL | source in-out | notes |`. Every clip
  gets a dateline (`CLIP_META` or the shot's `dateline`): `["22 JUN 2020", "WWDC · Rosetta 2"]`. Take the date and
  place from the company's own event page or press release, not from memory.

## Source pages (`assets/evidence/`, `config/evidence.json`)
```
node src/hyperframes/kits/3d-story-kit/build/evidence.cjs src/hyperframes/videos/<slug> \
  "https://www.apple.com/newsroom/2020/11/apple-unleashes-m1/" "the exact sentence as printed on the page" apple-m1-2020-1.png --date "November 10, 2020"
```
- Needs a cached puppeteer-core (`npx -y puppeteer-core` once) and HyperFrames' chrome-headless-shell in
  `~/.cache/hyperframes/chrome/` (present once any HyperFrames render has run).
- This writes a 4320x2700 PNG, with the phrase at about 45% height, and an `evidence.json` entry with the phrase's
  line boxes (`rects_device_px`). The page shot highlights exactly those lines.
- **Quote the page exactly**: copy the sentence from the page. Matching is case-sensitive and only collapses
  whitespace, so special hyphens, curly quotes and non-breaking spaces must match too (copy, don't retype). The
  tool fails if the phrase is missing or appears twice.
- **Open the PNG.** Fixed bars (nav, cookie banners) are hidden by default. Hide others with `--hide "css,selectors"`
  and give slow pages `--wait 10`. A paywall, bot wall or 403 means another route: the same page's Wayback Machine copy
  (`https://web.archive.org/web/2012/<url>`, and say "via Wayback Machine" in `src`), or another outlet. Never
  screenshot a broken page.
- Use one PNG per quoted claim. Two shots from the same page need two captures with different phrases. The page's
  date goes into the shot's `src` line.
- Photos from a source article (teardown pictures, product shots) go in `assets/evidence/` or `assets/img/`, credited
  to the outlet.

## HD memes (`assets/memes/`, `config/memes.md`)
- **Resolution gate**: at least 1080 px on the short side. Green-screen cuts come from 1080p+ YouTube green-screen
  uploads (`yt-dlp` plus `-ss/-to`, 3 s, silent, 30 fps, crf 12–14). Stills come from Wikimedia Commons originals.
  If only an upscale or an AI re-creation exists, skip that meme.
- **Key test** before use: one frame through `chromakey=0x00ff00:0.16:0.06,despill=green` over grey. The edges must
  be clean. Crop any channel watermarks out.
- **Cutout stills** (people, objects): `swift src/tools/cutout.swift in.jpg out.png`. Look up the Commons author and
  licence through the API (`prop=imageinfo&iiprop=user|extmetadata`) and write the credit line.
- About one meme every 13 s at most, each used once, big and readable. Never Pikachu or the skeptical kid.
- Row: `| file | beat | res | dur | source (t in-out) | uploader / licence | key | crop | notes |`.

## 3D models (`config/models.md`)
See three.md, "Models". Credit line: `"<model name>" by <author>, CC BY 4.0, via Sketchfab`.

## Own footage
List the user's recordings with what each shows, its safe seconds, and its privacy notes (serials, names, plans,
reflections). M1's index: `old_backup/recordings/INDEX.md`. Set video.json `recordings` to their folder. Never use a
take the index marks private.

## CREDITS.md and the upload description
`config/CREDITS.md` gets one section each for official footage (clip, source URL, source seconds), source pages, 3D
models, memes and photos (author and licence), stock, sound (music CC BY credit line, SFX authors) and own footage.
`upload.txt` repeats the required attributions in short form (CC BY / CC BY-SA need the author, licence and link)
and lists the sources the viewer can check. No AI disclosure.
