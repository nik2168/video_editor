# Packaging: title, thumbnail, description, upload kit

The reference's packaging is almost empty on purpose: a four-word title, a one-word thumbnail, a
three-line description, no tags, no chapters. The title and the thumbnail make one sentence between
them ("this app fixes the OS" + a one-word reaction). We keep that restraint and add the house
rules. Where a user rule and the reference disagree, the user rule wins (section 7).

## 1. What the reference did (facts from its YouTube page)

| Field | Reference |
|---|---|
| Title | "This App Fixes MacOS": 4 words, 20 characters, a plain claim, no app name |
| Thumbnail | `refs/thumb.jpg`: the video's cream background, the app icon, four feature glyphs, one word |
| Description | a one-line first-person hook ending in a subscribe nudge, a labelled official download link, one personal link, 7 hashtags |
| Tags | none |
| Chapters | none |
| Category | People & Blogs |
| Result | 1.03M views; the channel had 4.6K subscribers when checked on 2026-10-19 |

## 2. Title rules

- **3 to 5 words, 30 characters or fewer.** It must read whole on a phone.
- **A plain claim about the Mac or the annoyance. The app's name is not in it.** Nobody searches for
  an app they haven't heard of. They click on their own problem. The name goes in the description,
  the tags and one hashtag.
- Title Case, no colon, no ellipsis, no emoji, no caps-lock word, no number unless it is the claim.
- The claim must be one the video proves. "Fixes" needs the fix on screen. "Free" needs the price
  page. "Replaces five apps" needs five named apps. (`thumbnail-research-first`: a title never
  claims what the video contradicts.)
- "macOS" is written the way Apple writes it.
- Never reuse the reference's title or a one-word change of it.
- The thumbnail word must not repeat a title word. Lint each pair:
  `python3 .claude/skills/yt-package/title.py --title "…" --thumb "…"`. Its "no number" flag is
  advisory here.
- Write 5 candidates. Put the top 3 in the kit.

Example titles in this shape. Each is for a kind of app, not a promise about a specific one; the
claim has to be checked against the real app first.

| Kind of app | Title | Characters |
|---|---|---|
| launcher | I Stopped Using Spotlight | 25 |
| window manager | Mac Windows, Sorted at Last | 27 |
| clipboard manager | The Clipboard macOS Forgot | 26 |
| menu-bar organiser | My Menu Bar Fits Again | 22 |
| terminal | The Mac Terminal Grew Up | 24 |
| Finder replacement or add-on | This Free App Fixes Finder | 26 |
| app switcher | Cmd Tab Works Properly Now | 26 |
| system monitor | See What Your Mac Is Doing | 26 |
| developer utility pack | Every Mac Developer Needs This | 30 |
| all-in-one utility | One App Replaced Five Others | 28 |

## 3. Thumbnail spec

Measured on `refs/thumb.jpg` (1280x720).

**Layout**

| Element | Reference | Ours |
|---|---|---|
| Background | flat cream `#EBE4DA`, the same as the video's cards. No gradient, texture or border. | the kit's paper colour, flat |
| App icon | the real icon as a 280 px rounded tile, centred horizontally (x 500 to 779), top at y 65, soft shadow under it | the real icon from the app bundle or official repository, 270 to 300 px, same place |
| Glyphs | four flat black glyphs, 90 to 155 px, each tilted 10 to 20 degrees, two each side of the icon: upper left (centre near 240, 170), upper right (1000, 170), lower left (210, 425), lower right (1115, 395) | four glyphs, same ring, sizes varied a little, alternate the tilt direction |
| Word | one word with a full stop, condensed bold grotesk, near-black `#272624`, mixed case, cap height about 160 px, centred under the icon (x 432 to 910, y 428 to 624) | one word, same place and weight |
| Everything else | nothing: no face, no arrow, no badge, no screenshot, no second colour | the same |

**Which glyphs.** One glyph per tool, for the four tools the video spends the most time on, in script
order clockwise from upper left. Each must be readable at feed size as an everyday object: a terminal
prompt, a pointer hand, a speaker, a moon, a clipboard, a window, a magnifier, a battery, a folder, a
keyboard key, scissors, a camera. Draw them as flat black shapes from an open-licence icon set
(Lucide, Phosphor or Tabler, filled styles). Don't use SF Symbols in a thumbnail and don't use
another app's logo as a glyph.

**The one-word rule.** One word and a full stop. It is the viewer's reaction, not a description.
It may not repeat a title word and may not be the reference's word ("Finally."). Two words are
allowed only if the first is "At" or "No".

Candidate words:

| Feeling | Words |
|---|---|
| relief | Fixed. Solved. Sorted. Better. At last. |
| surprise | Free. Really. Wait. Oh. |
| complaint answered | Enough. Missing. Why. |
| replacement | Gone. Switched. Done. |

**Type.** A condensed bold grotesk with squared curves. `thumb.py` sets the word in Antonio 700
(`src/assets/fonts/antonio-latin-700-normal.woff2`), ink `#272624`, never pure black. The kit's glyphs are Lucide
outlines; for a filled glyph pass an image path in `--glyphs`.

**Three variants, after research** (user rule, `thumbnail-research-first`):
1. Research first: `uvx yt-dlp "ytsearch25:<app type> mac" --flat-playlist -J`, take each channel's
   median from its last 40 uploads, and rank videos by views divided by that median. Click rate is
   not public, so say that this ratio stands in for it.
2. Make 3 variants sized for Studio's "Test & compare":
   - **A, the paper layout** above (the house style for this lane).
   - **B, the annoyance shown**: one real crop of the problem or the fix from our own recording,
     large, on the same cream, with the one word.
   - **C, the search leader's layout** for this app type, rebuilt with our own assets and the
     promise turned positive.
3. Check all three in a mock feed beside the leaders, and as a 168 px phone strip.

Build: an HTML page per variant in `src/hyperframes/thumbnails/<slug>/`, screenshot at 1280x720.
The paper layout has a generator:
`python3 src/hyperframes/kits/paper/thumb.py <slug> --icon <app-icon.png> --word "<word>" --glyphs terminal,mouse,volume-2,moon`.
It writes the HTML (nudge it by hand, then `node shot.cjs <out.png> <page>.html` in that folder) and
`output/<slug>/thumbnail-1-paper.png`. Glyph names are the Lucide files in `src/hyperframes/kits/paper/icons/`.
The word is set in Antonio Bold.
Output files must be named `output/<slug>/thumbnail-<n>-<name>.png` or they're hard to find when uploading by hand
them.

## 4. Description template

The reference's shape with the house additions. The first line is the hook from the script, in the
first person.

```
<One first-person line: what you found and what it fixes.>

👇 Download <App> (official <site | GitHub>) 👇
<official URL, copied from the app's own About window or README>

Tested: <App> <version> on macOS <version>, <Mac model>, <month year>. <Free and open source | Free | price>. Not sponsored.

<One question for the comments, the same one the video ends on.> 👇

Sources: <official pages shown in the video, each as name (url)>.


My links:
<paste your Instagram link>
<paste your second channel or site link>

#mac #macos #<appname>
```

Rules:
- **The download link is the official one and is labelled as official.** Check it against the link
  inside the installed app. Never link a mirror, a download portal or a store listing the developer
  doesn't name.
- "Not sponsored" stays only if it is true. If the developer gave anything, say so in that line.
- The "Tested" line carries the caveats the voice left out (`script.md` section 9).
- **3 hashtags**, the app's name last. YouTube shows the first three above the title. The reference
  used seven generic ones.
- No chapters by default (the reference has none, and house story videos have none). Add them only
  if the user asks, with `/yt-chapters`.
- A music or SFX credit line is added only if the edit used anything that needs one.
- The user's links stay as `<paste …>` placeholders until the user fills them. Don't guess handles.

## 5. Upload kit (`output/<slug>/<slug>.upload.txt`)

The user reads this file and uploads **manually** in Studio (no API upload). Copy the format exactly (the model is
`output/fable-5-2-short/fable-5-2-short.upload.txt`).

```
==== TITLE (pick one) ====
1. <title one>
2. <title two>   <- note for Nik goes after an arrow, never on its own line
3. <title three>

==== DESCRIPTION ====
<the description from section 4, final text only>

==== TAGS ====
<tag>, <tag>, <tag>

==== THUMBNAILS ====
thumbnail-1-<name>.png: <one-line note>
thumbnail-2-<name>.png: <one-line note>
thumbnail-3-<name>.png: <one-line note>

==== PINNED COMMENT ====
<the comment question> 👇

==== NOTES FOR NIK (not for YouTube) ====
- <length, aspect, voice used, flags, what was checked, anything to listen for>
```

Format rules (from `youtube-uploader`, 2026-11-06):
- **No prose in TITLE, TAGS or DESCRIPTION.** TITLE is one title per line. A line of commentary
  becomes a title option. TAGS is split on commas and on newlines, so a sentence there becomes junk
  tags. All commentary goes in NOTES FOR NIK.
- Annotate a title only with `   <- note` on the same line.
- THUMBNAILS lines are `file.png: note`, with the colon.
- Keep the `==== NAME ====` headers as written.
- The kit never publishes by itself: the user uploads the mp4 in Studio and pastes the fields by hand.

**Tags decision.** The reference has no tags and still reached a million views, so tags are not what
drives this lane. We fill TAGS anyway, with **8 to 12**, because this lane is search-led
(`macos-lane`) and an unfamiliar app name is where tags are still said to help: the app's name, its
common misspellings and mishearings, "<app> mac", "<app> review", the app type ("mac menu bar app"),
the well-known equivalent on another platform, and two or three of the search phrases from
`macos-lane` ("best mac apps", "macos tips"). No tags for tools the video doesn't show.

**Category.** The reference is filed under People & Blogs. Ours stays on the uploader's default,
Science & Technology (`categoryId` 28).

**Captions.** Ship the SRT built from the voice's word timings, as other kits do.

## 6. Voice, AI disclosure and the synthetic flag

**User, 2026-11-26: no AI disclosure in any description, synthetic flag always off, whatever the voice. This overrides the table below.**

| Narration voice | "AI disclosure:" paragraph in the description | Studio "altered or synthetic content" |
|---|---|---|
| `nikhils-personal-voice` (the user's own clone, the default here) | no | off |
| any other voice (the Mark clone, Kokoro, a preset) | yes, above the links | off, unless the video uses someone else's likeness or realistic altered footage of real events |

- The flag is off by default in the uploader config and stays off (user decision, 2026-10-19).
- When the disclosure paragraph is needed, take the default wording from
  `.claude/skills/story-mode/packaging.md` section 4 and keep it true to this video: drop the stock
  footage sentence (paper-mode uses none) and say the screen recordings are the user's own.
- Write the voice used, and both decisions, in NOTES FOR NIK.

## 7. Where the user's rules override the reference

| Topic | Reference | Ours | Rule from |
|---|---|---|---|
| Tags | none | 8 to 12 specific tags | house kit format, search-led lane |
| Category | People & Blogs | Science & Technology | uploader default |
| Thumbnail count | one | three variants after outlier research, one of them the paper layout | `thumbnail-research-first` |
| Thumbnail word | "Finally." | a different word | nothing from a reference is reused |
| Description | hook, link, one social link | adds the tested line, sources, the comment question | house honesty notes |
| Hashtags | 7 generic | 3, app name last | only three are shown |
| Closing ask | like and subscribe | one comment question, optional plain subscribe line | `voice.md` |
| Synthetic flag, disclosure | not applicable (his own recorded voice) | section 6 | `synthetic-flag-off`, `ai-voice-disclosure` |

## 8. Publish timing (channel data to 2026-10-31, `publish-timing`)

- **7:30 PM IST** (14:00 UTC), the uploader's default slot. The audience is about 91% India, and the
  best long-forms all went public on an IST weekday evening.
- **Friday or Saturday** for the video most likely to travel. Sunday and Monday are weakest.
- **At least 3 days after the previous long-form**; 3 to 4 days is ideal (Tuesday and Friday).
- Mac videos take the even-week anchor slot; AI explainers take the odd weeks (`macos-lane`).
- Scheduled, never public straight from the tool.
