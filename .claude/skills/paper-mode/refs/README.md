# Reference study (2026-11-10)

Two sources, studied for structure and style only. **Nothing from either may appear in a video of
ours: no footage, audio, wording, logos or thumbnail words.**

1. **Rogi, "This App Fixes MacOS"**: 5:04, 16:9, 1.03M views (channel had 4.6K subscribers when
   checked on 2026-10-19). A first-person review of Vorssaint, a free, modular menu-bar utility app.
   The creator's own recorded voice, no face on camera. This is look A and the script model.
2. **Seven screenshots of a "card panel" explainer** (a talking-head ad-style video for an unrelated
   product). This is look B, a component library only. Nothing is known about that video's
   structure.

## Files

| File | What it is |
|---|---|
| `sheets/ref-0000-2s.png` to `ref-0500-2s.png` | contact sheets of the reference, one frame every 2 s, 5 columns by 6 rows, read left to right then down. The name is the start time: `ref-0100` covers 1:00 to 2:00. |
| `sheets/ref-overview-8s.png` | the whole video, one frame every 8 s |
| `panels/r1.png` to `r7.png` | the look B screenshots |
| `thumb.jpg` | the reference's thumbnail, 1280x720 |
| `transcript.srt` | Whisper small.en transcript. **Mishearings:** "Versant" and "Resant" are Vorssaint, "Keep-A-Wake" is Keep Awake, "Unsoulet" is Uninstaller, "Find the cut and paste" is Finder cut and paste, "Quit and close" is Quit on close, "lighting round" is lightning round, "grabs" is gripes. Read it for rhythm, never for facts or lines. |
| `cuts.txt` | scene-cut times from ffmpeg (scene score above 0.3) |

How each claim below was established: **[seen]** means checked on the sheets or images in this
folder, **[counted]** means computed from `transcript.srt` or `cuts.txt`, **[page]** means taken from
the build notes about the reference's YouTube page and not re-fetched.

## The numbers

| Measure | Value | Source |
|---|---|---|
| Length | 5:04 (304 s) | [counted] |
| Words | about 1,150 | [counted] from the transcript |
| Pace | about 225 words a minute overall; 255 in the hook, 204 to 221 in the sweep and lightning round | [counted] |
| Scene cuts detected | 78, or 15.4 a minute | [counted] `cuts.txt` |
| Gap between detected cuts | median 3.0 s, mean 3.9 s, longest 11.4 s (the editing use-case montage at 1:12) | [counted] |
| Real image rate | higher than the cut count: card-to-card cuts on the flat background are not detected, and spotlights move without a cut. About one new image every 2 to 4 s. | [seen] |
| Runtime by shot type | UI recording about 49%, proof about 26%, phrase cards about 24%, gag about 1% | [seen], counted over the 152 frames of the 2 s sheets, so good to a few points |
| Phrase cards | about 45 to 55 in the video, 0.7 to 2 s each, 2 to 6 words (three run 6 to 9 words) | [seen], estimate |
| Tools covered | about 22: 7 at depth or half depth, 5 in the sweep, 7 in the lightning round, 1 as the consolation, plus the missing feature | [counted] |

An earlier estimate in the build notes put the script at about 890 words and 175 words a minute, with
83 cuts, cards at 35% and proof at 15%. The counts above replace those.

## Beat by beat

Shot types: **card** (phrase card), **UI** (the creator's screen recording of the app or macOS),
**proof** (phone B-roll, another platform, a web page, his other work), **gag**. Accent words are in
asterisks. Speech is paraphrased.

| Time | What is said (paraphrase) | Shot | On screen |
|---|---|---|---|
| 0:00 to 0:05 | He thinks he has found the best Mac alternative to a known Windows utility pack | card x4 | opening words; that pack's logo over its name; the Apple logo beside "Mac"; a one-word card |
| 0:05 to 0:09 | What that pack is: many small fixes in one app | proof | two screenshots of its dark settings window, lists of toggles |
| 0:09 to 0:13 | The Mac equivalent's name, and what it is not called | proof, card | the app's repository README; a punch-in on the name with a highlight box; a card with a small flag and the wrong name in red-orange |
| 0:13 to 0:19 | It's modular: install what you need. And it's free | card, UI, proof | "is that it's *modular*"; the app's feature list dimmed, Install and Uninstall buttons visible; the README again with the single word "Free" lit |
| 0:19 to 0:24 | Tried it a month ago, has thoughts | card x3 | three plain cards, no accent |
| 0:24 to 0:27 | Start with the tool he uses most | card x2 | second card ends on *most* |
| 0:27 to 0:32 | Viewers of his earlier review will know; for the rest, a recap | proof, card | his channel page with that video's tile; "If you haven't," |
| 0:32 to 0:40 | A closed laptop on an external monitor needs the charger; unplug it and it sleeps | proof | four desk shots: closed laptop under the monitor, the monitor, the cable pulled out by hand |
| 0:40 to 0:47 | Keep Awake fixes it. Two switches; he always uses the lid-closed one | UI | menu-bar panel wide over the desktop, then punched in; the first switch lit, then the lid-closed row lit, the rest near black |
| 0:47 to 0:56 | The built-in terminal command keeps the Mac awake, but the monitor still goes off with the lid | UI, proof, card | a Terminal window with the command highlighted; the monitor on the desk; an empty cream beat |
| 0:56 to 1:00 | Icon and behaviour options | UI | the panel, then a punch-in on icon choices, colours and option switches, cursor flipping one |
| 1:00 to 1:07 | Next tool. On the other OS you can set volume per app | UI, proof | his desktop; the other OS's desktop, sound flyout and mixer sliders |
| 1:07 to 1:09 | The Mac has no such option, until now | card x2 | a greyed card for the first half, then "until *now*." |
| 1:09 to 1:22 | His use: music on the speakers, the editor in his headphones, instead of silence | proof, UI | his editing timeline; the mixer with one app row lit, then another; the music app; a waveform close-up; the editor again; animation code |
| 1:23 to 1:26 | Mouse fixes, "a big one" | UI | the panel's controls section opening |
| 1:26 to 1:30 | By default macOS treats external mice badly | card x2 | "By default"; "is in a *toxic* relationship" in green |
| 1:30 to 1:35 | Plug a mouse in and it feels wrong at once | card, proof, card | a card; a hand pushing a dongle into the Mac; "something is completely *wrong*" |
| 1:35 to 1:39 | Choppy scrolling, in the opposite direction | proof | Apple's home page being scrolled |
| 1:39 to 1:47 | The rant: two different devices, so why does one setting drive both | card, proof, card, UI | "Apple,"; "hear me out"; top-down keyboard and trackpad; "They are *not* the same object"; System Settings dimmed except the mouse rows |
| 1:48 to 1:49 | (silence) | gag | broadcast colour bars, about 1.4 s |
| 1:49 to 1:58 | The app fixes it: invert scrolling for the mouse only, like every other OS | card, UI, card x2, card | the app icon over "<App> fixes that"; the invert row lit and switched; "Scrolling *down* is *down*" with a small arrow, then the *up* version, both blue; three other OS logos popping in |
| 1:58 to 2:02 | Smooth scrolling too; mice are finally usable | UI, card | the settings pane with the smooth-scrolling block lit; a plain card |
| 2:02 to 2:14 | The screenshot tool beats the built-in one | UI | the utilities list with the row lit; the screenshot editor: a red scribble, a pixelated area, sticker ticks |
| 2:14 to 2:24 | Copy text from the screen without a screenshot first | UI | the list scrolling; a selection box dragged over text (first over one of his own cards, then over a block of lyrics); the text pasted into a floating note |
| 2:24 to 2:27 | Finder cut and paste, which he didn't expect to use | UI | the files section, the cut and paste row lit |
| 2:27 to 2:36 | The Mac's own way: copy, then a special paste shortcut to move | card x2, UI | "On mac" with the Apple logo; "one folder to another,"; two Finder windows with the keys as plain white text bottom-left, one shortcut at a time |
| 2:36 to 2:43 | The app restores the ordinary cut and paste keys | UI | the settings window; the "how to use" block lit; Finder again with the paste keys as text |
| 2:43 to 2:49 | He didn't expect to use it; now it's automatic | card x3 | three longer cards, the last with *presses* in red |
| 2:50 to 2:53 | Quit on close; he complained about this in the last video | proof | his channel page with a cream "subscribe :)" banner, then that video's tile |
| 2:53 to 3:06 | Some apps stay open after their last window closes; now the red button quits them | card, UI | "some apps like,"; the Dock wide, then punched in with a red box on the still-running app and the quit keys as text; the app's settings pane for the feature |
| 3:06 to 3:09 | The other OS does this better | proof | that OS's desktop; its close button highlighted with the tooltip |
| 3:10 to 3:20 | Stats: in the menu bar or their own menu; fun to watch under load | card, UI | a one-word title card, the whole word red-orange; the menu bar; the stats panel with live graphs across three frames |
| 3:20 to 3:24 | Network view and a speed test | UI | the panel wide; a punch-in on the network block; the cursor starts the test and the "Testing" row is lit |
| 3:24 to 3:33 | Battery power and health; disk health and usage | UI | power rows lit; the disk panel scrolled, the health row lit |
| 3:33 to 3:40 | Quick toggles: light mode, keyboard light, trash, eject | UI | the toggles list; one row lit at a time, then a group of five |
| 3:41 to 3:52 | Lightning round. Cleaning mode locks the keyboard and trackpad | UI, proof | the utilities list; the "keyboard locked" screen; a keyboard picture fading over the desktop; a close pan across real keys |
| 3:52 to 4:01 | A launcher like the system search; he prefers the system one | UI | the launcher's list scrolling; the system search answering a query |
| 4:01 to 4:06 | A floating quick panel, used once or twice | UI | an icon grid panel, then punched in |
| 4:06 to 4:17 | Uninstaller removes leftovers; Cleaner clears them after a normal uninstall | UI | the list with each row lit in turn; the cleaner's window |
| 4:17 to 4:24 | A package manager front end; a link cleaner | UI | the package window; the link-cleaner switch lit |
| 4:24 to 4:31 | There's much more he hasn't tried or didn't need | UI | the settings feature list scrolling |
| 4:31 to 4:41 | One thing he misses from the Windows pack: always-on-top windows; file dialogs are painful when editing and coding | card, proof | "Though there is *1* thing" fading in, numeral blue; the other OS's file window; his editor with a file dialog over it; code |
| 4:41 to 4:50 | The app solves the file half with a floating shelf | card, UI | "the *file* part of the equation" in green; a file dragged from Finder to the shelf, then into the editor |
| 4:51 to 4:58 | It replaced about three apps; try it if macOS annoys you the same way; it's free | card x4 | the app's name in blue; "3 separate apps for me"; a plain card; "with *macOS* as me" in green with the Apple logo |
| 4:58 to 5:04 | Three updates already; like, subscribe, goodbye | proof, card | the releases page scrolling; an empty cream end frame |

## Why it works

1. **Annoyance first.** Every deep tool opens with a problem from his own desk, then the fix. The
   feature name comes second.
2. **Honest verdicts.** He says which tools he opened twice and where he still prefers the built-in
   one. That makes the praise believable.
3. **The built-in way is tested**, not dismissed: the terminal command is shown and its exact
   shortcoming named.
4. **A fair nod to the other OS**, twice.
5. **Proof within about 2 s.** No claim sits on a card alone for long; the real screen follows.
6. **Cards never outlast their phrase.** The text on screen is always the words being spoken.
7. **His real work is the demo**: the editor, the music app, his animation code.
8. **A fast finish.** Thirteen seconds from "it replaced three apps" to the end.

## Look A: phrase cards (the reference)

All [seen] on the sheets; colours sampled from them.

| Element | Spec |
|---|---|
| Background | flat cream, `#EBE2D9` in the video (`#EBE4DA` on the thumbnail). No texture, grain, vignette or shadow. |
| Type | one bold Times-style serif, near black. About 7% of frame height from ascender to descender (roughly 76 to 80 px font size at 1080p). Sentence case as spoken, punctuation kept, lowercase start when mid-sentence. |
| Placement | one line, centred both ways. A long card still stays on one line (up to about 70% of the width). |
| Accent | at most one word (or one repeated word) per card. Red-orange about `#F66944`, blue about `#0170D2`, green about `#19BA70`. Most cards have no accent. |
| Accent meaning | red-orange: the problem, the negation, the surprise, a section title. Blue: directions and numbers, and the app's name once (in the verdict). Green: three uses, one ironic. The app's name is plain black in "<App> fixes that". |
| Icons | sometimes one small mark with the text: the Apple logo inline after "Mac" or "macOS", the app icon above the line, a flag above a word, an arrow after a direction, a product logo above its name. One card is logos only (three OS marks popping in). |
| Motion | hard cuts between cards. Inside a card the text is not always static: several sampled frames catch a line fading in (grey text) or being wiped in behind a soft edge. No slides, no bounces, no camera. |
| Length | 0.7 to 2 s. A card holds for its phrase and no longer. |
| Empty card | the bare background is used as a half-second breath (0:54) and as the end frame. |
| Title card | one section (stats) opens on a single word in the accent colour. Other sections are announced inside UI shots. |

**UI shots**

| Element | Spec |
|---|---|
| Wide | the full screen recording, edge to edge, desktop wallpaper visible, no device frame, no rounded corners, no drop shadow. |
| Punch-in | a cut or quick zoom until the panel or window fills the frame height (about 2.5x to 4x). |
| Spotlight | everything except the row being discussed drops to near black (about 10 to 15% brightness, wallpaper included). The lit row keeps its own rounded shape. The spotlight steps from row to row as each is named. |
| Cursor | real, visible, clicking live. It is not enlarged or ringed. |
| Key overlay | shortcuts appear as plain lowercase white sans text, bottom-left of the recording ("cmd + c"), with no keycap shapes. |
| Box | a thin red rectangle marks a Dock icon once; a highlight box marks a word on a web page twice. |
| Scroll-through | long panels and lists are scrolled once at a steady speed. |

**Proof shots**: full-bleed, no frame, no caption. Phone footage is handheld, close and daylit.
Another platform is shown with real screenshots or recordings. Web pages are shown as scrolled
recordings or punched-in stills.

**Gag**: one, the colour bars after the rant. The "subscribe :)" banner over his channel page is the
only other joke graphic.

## Look B: card panels (the seven screenshots)

All [seen] on `panels/`; colours sampled.

| Element | Spec | Seen in |
|---|---|---|
| Page | off-white `#FAF9F7` with one large soft curve shape in a slightly darker warm grey (`#EDE9E6`) sweeping from the lower left to the right edge | r1, r3 |
| Panel | one large rounded rectangle (corner radius about 3% of its width), a shade cooler than the page, with a faint square grid and a soft wide shadow | all but r2 |
| Cards | pure white, radius about 28 px at 1400 px wide, soft shadow, generous padding | r1, r4, r5, r6 |
| Type | a high-contrast serif for card headings and the big number; a grotesk in medium to bold for rows, pills and verdicts; near-black ink with a slight navy cast | all |
| Accent | one periwinkle, `#6D70F6`, for small labels, icon strokes, filled circles, bars and the payoff pill | r1, r3, r4 |
| Badges | green tick circle (`#55B56F`) and red cross circle (`#E86A54`), white glyphs | r4, r5, r6 |

Components:

| Component | Description | Seen in |
|---|---|---|
| Option card | small accent label ("Option 1"), serif heading, four rows; each row is a pale grey rounded bar with a small white icon tile and a short label | r1 |
| Pill list | four full-width white pills stacked, each with an accent circle holding a white arrow and a bold phrase; **the last pill is filled with the accent** and its circle inverts. The payoff. | r3 |
| Verdict cards | one large card with a big green tick, a three-line statement and a logo, beside two small cards stacked, each with a red cross and the rejected option. The large card appears alone first (r5), then the two small ones join (r6). | r5, r6 |
| Stat card | accent label, serif heading, a very large serif number, a one-line caption, a bar chart in the accent rising to the right, a footer chip | r4 right |
| Media card | accent label, serif heading, three tall rounded tiles with tick or cross badges and play buttons, a footer chip with the conclusion | r4 left |
| Logo pill | a white rounded pill with an app icon and its name, laid over full-bleed footage as a lower third | r2 |
| Headline | a logo and name centred near the top of the panel, a bold grotesk headline under it whose words arrive one at a time out of a blur | r7 |
| Name badge | top-left white pill with a small square photo and a serif name | r1, r3 to r6 |
| Video tiles | one or two tall rounded tiles at the right with a thin accent outline, holding the speaker | r1, r3 to r6 |

How we use look B: for comparison and verdict moments (the built-in way against the app, the
lightning-round verdicts, the "what it replaced" close), never as the base of the video. With no
face camera, a **video tile holds a screen recording or phone B-roll**, and **the panel goes full
width when there is nothing to show**. The name badge and the other product's logo are not used.

## Packaging facts

| Field | Reference | Source |
|---|---|---|
| Title | "This App Fixes MacOS", 4 words, 20 characters, no app name | [page] |
| Category, tags, chapters | People & Blogs; no tags; no chapters | [page] |
| Description | one first-person hook line with a subscribe nudge; a labelled official repository link between pointing-down emoji; one social link; 7 hashtags (5 generic, the OS, the app's name) | [page] |
| Thumbnail | cream `#EBE4DA`; the app icon as a 280 px tile, top centre; four black feature glyphs tilted around it (terminal, pointer hand, speaker, moon); one condensed bold near-black word with a full stop, cap height about 160 px, centred below | [seen] `thumb.jpg` |

Our rules for these are in `../packaging.md`.

## What we deliberately do differently

| Topic | Reference | Ours |
|---|---|---|
| Material | his footage, voice and words | our own script, recordings, B-roll and stills. Nothing of his is reused, including his title and thumbnail word. |
| Presenter | his recorded voice | the user's cloned voice (`nikhils-personal-voice`); no face camera, so look B tiles hold screen or desk footage |
| Pace | about 225 wpm | 170 to 175 wpm in complete, natural sentences. Fewer tools (14 to 16), not faster speech. |
| Angle | a video editor who moved from Windows | a developer (`macos-lane`) |
| Facts | his say-so | every tool checked on the installed app and logged in `facts.md` before scripting |
| Comparisons | his own Windows PC | official documentation or product pages only |
| Assets | his channel banner gag, a web page scroll | real marks only, any asset at most twice, no stock or AI footage, few soft SFX (`story-asset-rules`) |
| Screen | his desktop with folders showing | a clean desktop, private paths out of frame, and the user is asked before any recording |
| Closing | like and subscribe | one comment question and a calm sign-off |
| Packaging | no tags, People & Blogs, one thumbnail | 8 to 12 tags, Science & Technology, three researched thumbnail variants, a tested line and sources in the description |
| Upload | (unknown) | scheduled for 7:30 PM IST, synthetic flag off, AI disclosure only if the voice is not the user's own |
