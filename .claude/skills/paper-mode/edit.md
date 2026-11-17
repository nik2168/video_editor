# Editing: shot lists for the paper kit

A chapter is one JSON file in `build/shotlists/`, read in filename order (`01-hook.json`, `02-keep-awake.json`).
`assemble.py` turns them into the video. Never edit `compositions/` or `index.html`.

```json
{"title": "Keep Awake", "shots": [
  {"type": "phrases", "lines": ["Let's start with the tool", "that I actually use the *most*"]},
  {"type": "ui", "at": "it lives in the menu bar", "src": "assets/rec/s02-keep-awake.mp4", "from": 3.5,
   "cam":  [{"at": "you get two options", "rect": [1820, 60, 620, 700]}],
   "spot": [{"at": "the first one", "rect": [1850, 380, 560, 64], "until": "and the second"},
            {"at": "and the second", "rect": [1850, 452, 560, 64]}]}
]}
```

## 1. Time

| Where | Value | Means |
|---|---|---|
| a shot's `at` | a phrase | the shot starts on those spoken words (searched forward from the previous shot) |
| | a number | seconds after the chapter start |
| inside a shot (`at`, `until`, `countAt`…) | a phrase | searched forward from the shot's own cue |
| | `"phrase|+0.3"` | the phrase, shifted |
| | a number | seconds after the shot start |

- A shot runs until the next shot starts. **Every change of shot is a hard cut.** There are no transitions.
- Write phrases as `build/words.json` spells them. If a cue is not found the assembler prints the next 14 words it
  was searching, so copy from there. A misheard name gets a number instead.
- The first shot of the video starts at 0 whatever its cue says. The first shot of each later chapter sets where
  that chapter starts.
- With no voice (`"voice": null` in `build/paper.json`) every `at` is a number and each file needs `"dur"`.

## 2. Shot types, look A

| Type | Fields | Notes |
|---|---|---|
| `phrase` | `text`, `color` (`red` default, `blue`, `green`), `mute`, `icon`, `icons`, `iconSide: "left"`, `fade: false` | One line. `*word*` takes the colour. `mute: true` greys the whole line (the setup before a gag). `icon` sits above the text; `icons` pop in one by one. |
| `phrases` | `lines`, `color` | A run of phrase cards. Each line is cued by its own words, so no `at` is needed. A line can be an object with any `phrase` field. |
| `ui` | `src`, `from`, `cam`, `spot` | A recording or a still, full bleed. See section 3. |
| `proof` | `src`, `from`, `push` (default 1.05, `1` for none), `fit: "contain"` | B-roll or a still, full bleed with a slow push. `contain` puts a still on paper with a shadow, for a small screenshot. |
| `bars` | none | SMPTE colour bars. The gag card. |

Any shot takes `over`, a list of overlays, each with `at` and optional `until`:

| Overlay | Looks like |
|---|---|
| `{"keys": "cmd + opt + v"}` | plain white lowercase text, bottom left of a recording |
| `{"pill": "Name", "logo": "assets/img/x.png"}` | a white logo pill, lower third |
| `{"cap": "macOS 27.0"}` | a small dark caption, bottom centre: where caveats go |

### Card rules
- A card shows the **2 to 6 words being said**, and is gone when they are. The assembler warns past 3.2 s.
- One coloured word a card at most, and most cards have none. Red-orange for the problem, the negation or the
  surprise; blue for directions, numbers and the app's name in the verdict; green for the good or specific thing.
  A one-word section title is `"*Stats*"`, all colour.
- Opinion lines get cards (the hook, a rant, a verdict, a transition). A line that describes a click is covered by
  the recording.
- A card that starts mid-sentence starts lowercase. Keep the script's punctuation.

## 3. Recordings: camera and spotlight

All rectangles are `[x, y, width, height]` **in the recording's own pixels**. Read them off a frame:
`ffmpeg -ss <t> -i assets/rec/<take>.mp4 -frames:v 1 f.png`, then open it and note the corners.
A 16:10 recording is cropped to 16:9, so 60 source rows vanish top and bottom at 2880x1800: keep rectangles
inside that.

| Field | Entry | Does |
|---|---|---|
| `from` | seconds | where in the take the shot starts playing |
| `cam` | `{"at", "rect", "pad": 1.5, "zoom", "dur": 0.7}` | punches in so `rect` sits in the middle, with `pad` times its size of room. `"rect": "full"` pulls back out. An entry with no `at` (or 0) starts the shot already punched in. |
| `spot` | `{"at", "rect", "until", "dim": 0.85, "r": 14}` | dims everything outside `rect`. Without `until` it holds to the end of the shot. |

- The rhythm of one deep tool: full view for a beat → punch in to the panel → spotlight each row as it is named →
  cut away.
- Spotlight the **row**, not the word: the whole setting line, label and toggle together.
- Move the spotlight by ending one and starting the next on the same cue.
- Zoom is capped at 4x. A 2560x1600 take stays sharp to about 2.6x at 1080p; past that, record the panel larger.
- In 9:16 a landscape take is cropped to a centre strip. Start every `ui` shot punched in on the panel.

## 4. Shot type, look B: `panel`

```json
{"type": "panel", "at": "there are two ways", "tile": {"src": "assets/rec/s04-mouse.mp4", "from": 12},
 "cards": [ {"kind": "option", "label": "Option 1", "title": "Built-in way",
             "rows": [{"icon": "terminal", "text": "Open Terminal", "at": "open terminal"}]} ]}
```

| Field | Means |
|---|---|
| `cards` | 1 to 3 cards side by side (stacked in 9:16) |
| `tile` | `{"src", "from", "at"}`: a rounded video or image tile at the right. Leave it out and the panel takes the full width. |
| `badge` | `null` hides the name badge. The default comes from `build/paper.json` (`{"name", "img"}`). |

| Card `kind` | Fields | Use for |
|---|---|---|
| `option` | `label`, `title`, `rows: [{icon, text, at}]` | two ways of doing something, side by side |
| `pills` | `rows: [text or {text, icon, at, payAt}]`, `payoff` (default true) | a list where the last line is the answer: it fills with the accent |
| `verdict` | `good: {text, logo, logoText, at}`, `bad: [text or {text, at}]` | one right way against two wrong ones |
| `stat` | `label`, `title`, `value`, `pre`, `suf`, `dp`, `sub`, `bars: [..]`, `chip`, `countAt`, `chipAt` | a number that counts up, with bars and a footer chip |
| `reveal` | `logo`, `logoText`, `text`, `textAt`, `stagger` | a headline that blurs in word by word; use alone, with `"badge": null` |

- Every card and row takes `at`. Without one they stagger in from the shot start. With a voice, cue each row on the
  words that name it.
- `icon` is a name from `src/hyperframes/kits/paper/icons/` or a path to an image. `*word*` in a row or chip is bold.
- Row text is 2 to 4 words. Four rows a card is the ceiling. Two option cards, or one pills card, a panel.
- In 9:16 a panel with a tile holds one card; the assembler stops otherwise.
- Every number in a `stat` is in `facts.md`.

## 5. When to use which

| The script is… | Use |
|---|---|
| an opinion, a hook, a transition | `phrases` |
| showing the app do something | `ui` |
| a physical thing or another product | `proof` |
| "there are two ways" / "it doesn't need X, Y or Z" | `panel` with `option` or `pills` |
| the final judgement | `panel` with `verdict`, or a phrase card |
| one number that matters | `panel` with `stat` |
| the app's own tagline | `panel` with `reveal`, or a `pill` overlay on a recording |
| a silent beat after a rant | `bars` |

## 6. Pacing targets (measured on the reference)

| Measure | Reference | Aim |
|---|---|---|
| Cuts a minute | 15.4 (median gap 3.0 s, longest 11.4 s) | 14 to 18 |
| Recording share | about 49% | 45 to 55% |
| Proof share | about 26% | 15 to 25% (cards cover what we can't film) |
| Phrase card share | about 24% | 20 to 30% |
| Panels | none | up to 10%, at most one a chapter |
| Gags | 1 | 1 or 2 |

`assemble.py` prints the cut rate and the shares on every run.

## 7. Config: `build/paper.json`

| Key | Default | Means |
|---|---|---|
| `aspect` | `"h"` | `"h"` 1920x1080, `"v"` 1080x1920 |
| `voice` | `"assets/voice/vo.wav"` | `null` for a silent build timed by numbers |
| `lead` | `0.05` | seconds a shot starts before its word |
| `tail` | `0.8` | seconds after the last word |
| `badge` | `{"name": "Code Nik", "img": null}` | the panel badge; `null` for none |
| `accent` | `"#6d70f6"` | the panel accent |
| `musicVolume` | `0.25` | gain of `assets/music/bed.wav` when it exists |

Colours of the paper, ink and the three card accents are CSS variables at the top of `paper.css`. Change them there
for the whole kit, never per video.

## 8. Gotchas
- A `<video>` cannot sit inside a timed element, so the kit emits each recording as a sibling of its shot and gives
  the spotlight layer the same camera transform. Don't wrap shots in your own timed elements.
- Stills are detected by extension. A `.gif` is treated as a still.
- `from` plus the shot's length must not run past the end of the take: the last frame freezes.
- The count-up in a `stat` formats with thousands separators. Use `pre`/`suf` for `$` and `%`, `dp` for decimals.
- `check` flags grey `mute` cards for contrast when the grey is lightened. Leave `--mute` as it is.
