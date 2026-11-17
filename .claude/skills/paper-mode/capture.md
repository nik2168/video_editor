# Capture: screen recordings, phone B-roll and stills

Everything on screen in a paper-mode video is ours: the user's own screen recordings, the user's own
phone footage, and stills of official pages. Nothing is taken from a reference video or from another
creator. Recording starts only after the script is approved (`script.md` section 12).

## 1. Before anything is recorded

- **Ask the user before recording their screen, every time.** Say what will be recorded, for how
  long, and which apps will be open. The user may prefer to record the takes themselves from the
  take list in section 3. (User rule, `macos-lane`.)
- Agree who records: the user with the macOS screenshot toolbar (Cmd + Shift + 5, "Record Entire
  Screen"), or the session with the user's go-ahead.
- Recording is a light job. Whisper, TTS and renders are not; never run those while a recording is
  in progress, and never two of them at once (`no-parallel-ml-jobs`, 8 GB machine).

## 2. Screen setup checklist

| Item | Setting | Why |
|---|---|---|
| Resolution | the built-in display at its native 2560x1600. No external monitor, no mirroring. Confirm the file with `ffprobe` after the first take. | punch-ins need every pixel |
| UI scale | if rows look small, pick the "Larger Text" option in System Settings > Displays for the session, so each control covers more pixels | a menu-bar panel is small; the edit zooms 2.5x to 4x into it |
| Frame | the video is 16:9 and the screen is 16:10. Only a 2560x1440 band is used. **Keep the action in the top 1440 px** (menu bar included) and hide the Dock (auto-hide on) unless the Dock is the subject. | the bottom 160 px is cropped |
| Wallpaper | one calm built-in wallpaper, low contrast, no text, the same for every take | the dimmed spotlight reads badly over a busy picture |
| Desktop | no files or folders (Finder > Settings, or move them to a temp folder), no widgets, no Stage Manager strip | private names, clutter |
| Menu bar | only the app under review, plus the system items you can't hide. Quit or hide other menu-bar apps. Remove the user name item (fast user switching) and the Wi-Fi name if shown. | tidy and private |
| Notifications | Focus > Do Not Disturb on. Quit chat, mail and calendar apps. | nothing pops into a take |
| Private paths | Finder sidebar, window titles, Terminal prompt, browser bookmarks bar, recent files, account avatars, email addresses, serial numbers | crop is the fallback, not the plan |
| Terminal | a clean profile, large font, a short prompt without the user or host name (`PS1='$ '` for the session), a cleared scrollback | the built-in-way shots are read closely |
| Demo files | a folder made for the video with neutral names (`demo/notes.txt`, `demo/photo.png`) | Finder takes show file names |
| Appearance | pick dark or light once and keep it. Dark panels sit well on the cream cards. | consistency between takes |
| Cursor | default size, no highlight ring. Don't enable click-flash effects. | the spotlight does the pointing |
| App state | set the app to the state the script starts from (tools off before a "switch it on" take). Note the app version in `facts.md`. | the fix must be seen happening |
| Audio | no microphone. System audio only when the take is about sound, and then nothing copyrighted playing. | voice is added later; music in a take can't be published |

If something private does get into a take, re-record it. Blur or crop only when a re-record is not
possible, and check the final frames.

## 3. Takes

**One take per tool**, named in script order: `input/<slug>/rec/s02-keep-awake.mov`, then
`s03-...`. A tool with two demos gets `-a` and `-b`. Don't record one long session and hunt through
it later.

The takes in `input/<slug>/rec/` are the originals. The video uses a copy in the project:
`ffmpeg -i input/<slug>/rec/s02-keep-awake.mov -an -c:v libx264 -crf 16 -pix_fmt yuv420p src/hyperframes/videos/<slug>/assets/rec/s02-keep-awake.mp4`
(keep the native resolution, so punch-ins stay sharp). Shot lists point at `assets/rec/...`.

How to move:
- Start and end every take with **2 s of stillness** (cursor parked, nothing changing).
- Move the cursor **slowly and in straight lines**. No circling, no wiggling to "point".
- **Pause a full beat (about 1 s) before every click and another after it.** The punch-in lands in
  the first pause and the result is read in the second.
- After a click, move the cursor **off the row** so it doesn't cover the label or the switch.
- One action per beat: open the panel, pause, move to the row, pause, click, pause.
- Open the panel or window in the **same screen position** in every take, so cuts between takes
  don't jump.
- For a "switch it on" tool, record the **off state, the click, the on state, and the effect** (the
  thing that now behaves differently). The effect is the proof; the switch alone is not.
- For the built-in way, record it **really failing** (the command running and the problem still
  happening, or the setting that doesn't exist).
- Scroll-through takes (the dashboard sweep, a long feature list, a changelog): one steady scroll at
  an even speed, about 3 to 4 s per screen height, no stops. Record a second pass slower in case.
- Typing: type at a calm, even speed, or paste. Fix typos by re-recording.
- Each take runs 10 to 40 s. Record each twice and keep both.

After each take, grab one still (a single `ffmpeg` frame is a light job) and check it for private
text, a notification, or a wrong state.

## 4. What the shot list needs from each recording

Keep `input/<slug>/rec/takes.md` while recording. The shot list is built from it, so each row must
answer these:

| Field | Example | Notes |
|---|---|---|
| Take file | `s02-keep-awake.mov` | plus resolution and duration |
| Script beat | s02, the sentence "The second switch keeps it running with the lid closed" | every take serves a sentence; a take with no sentence is not used |
| Events with times | `2.1 panel opens`, `5.4 cursor reaches row`, `6.6 click`, `8.0 cursor leaves` | seconds inside the take, to 0.1 s |
| Spotlight target | the row labelled "Keep going with the lid closed" | the exact UI label, so the right row is found again |
| Spotlight rectangle | `x 1730, y 395, w 500, h 62` | in source pixels, measured on a still from the take. One rectangle per spotlit row. If the panel scrolls during the spotlight, say so. |
| Spotlight timing | from 5.0 to 8.5 in the take, on the words "lid closed" | **when** the dim starts and ends, in take time and as the spoken cue |
| Framing | wide (whole screen), panel (panel fills the height), row (row fills the width) | the reference goes wide, then panel with the spotlight; row framing is rare |
| Second target | next row spotlit at 9.2 | when the spotlight walks down a list, one rectangle and time per row |
| Key overlay | `cmd + x` from 3.0 to 5.0 | for shortcut demos: the keys as plain text, shown while they are pressed |
| Usable range | 1.5 to 11.0 | the part with no mistakes |
| Problems | "notification at 14 s", "typo at 20 s" | so the edit avoids them |

A spotlight needs room: at least 0.5 s of still frame before the dim starts and after it ends. That
is what the pauses in section 3 are for. If a take has no pause around a click, re-record it rather
than fixing it in the edit.

## 5. Phone B-roll

B-roll shows what a screen recording can't: the physical cause of an annoyance. The reference uses
about nine short desk shots in five minutes, all handheld, close, in daylight.

How to shoot:
- Landscape, 4K or 1080p at 30 fps, exposure locked, daylight from the side, no flash.
- Hold each shot **8 to 10 s** (the edit uses 2 to 4 s). Phone braced on the desk or held with both
  hands. One slow move at most.
- Plain desk, nothing private in frame: no mail, cards, sticky notes, or a readable screen with
  personal content.
- **No face and no reflection of the user** in a dark screen or a glossy lid. Hands are fine.
- No brand logos other than the Mac and the accessory being discussed.
- Sound is not used.

The standard list. Shoot only the ones the script calls for:

| Clip | What it shows | Script beat it serves |
|---|---|---|
| `b-lid-closed` | the laptop closed on the desk, cable attached, monitor above | "I run it closed under a monitor" (deep tool 1, the annoyance) |
| `b-unplug` | a hand pulling the charger or cable out | "the moment I unplug it" |
| `b-monitor` | the external monitor showing the desktop, then (second clip) dark | "the monitor goes off anyway" (the built-in way fails) |
| `b-plug-mouse` | a hand plugging a mouse or its dongle into the Mac | "plug a mouse in and something feels wrong" |
| `b-scroll` | a finger on the mouse wheel, the screen visible and moving the wrong way | "it scrolls the opposite way" |
| `b-keyboard-top` | top-down shot of keyboard and trackpad | "a trackpad and a mouse are different devices" |
| `b-keyboard-macro` | slow close pan across the keys | cleaning, keyboard backlight, dust |
| `b-headphones` | headphones or earbuds next to the Mac | per-app volume: "music on the speakers, the call in my ears" |
| `b-ports` | drives, hubs or SD cards plugged in | eject, disk tools |

Add app-specific clips by the same rule: one physical action or object per clip, tied to one
sentence. Log each clip in `takes.md` with the sentence it serves. Each clip is used **at most
twice** in a video (user asset rule).

**When there is no B-roll** (the user can't shoot, or the annoyance has nothing physical): use a
phrase card for the sentence. A card is always an acceptable picture for an opinion line. Next best
is a recording of the built-in setting with its row spotlit. Never fill the gap with stock footage,
AI-generated images or someone else's clip.

## 6. Stills and comparison shots

- **Official pages only**: the app's own site or repository page (name, tagline, price or license,
  release notes), Apple's pages and support articles, and the other platform's official product or
  documentation pages for an "over there it exists" comparison.
- The reference recorded its comparisons on the creator's own Windows PC. We have no such machine, so
  the comparison is an official documentation or product page, cropped to the feature.
- No screenshots from other people's videos, blogs, forums or image search.
- Capture stills headless at high pixel density (the `real-page-captures` recipe: `npx
  puppeteer-core` with the HyperFrames Chrome), at least 2x, wide enough for a punch-in.
- Check what the page shows on the capture date and note the URL and date in `facts.md`. The
  description lists these under sources.
- The app's real icon comes from the installed app bundle or the official repository. Real marks
  only, never redrawn.
- Scroll shots of a page (a changelog, a release list) are screen recordings of the real page, taken
  with the same rules as section 3.
- The user's own channel page or an earlier video may be shown as a callback. Record it logged out or
  crop the account area.

## 7. Which reference beat used which proof

Verified on the frame sheets in `refs/sheets/`. Use it to choose the proof for a similar sentence.
Times are from the reference.

| Time | The sentence is about | Proof used | Kind |
|---|---|---|---|
| 0:05 | what the well-known equivalent on another platform is | that tool's settings window, two screenshots | still, other platform |
| 0:09 | the app's name | the repository README, then a punch-in on the name with a highlight box | official page |
| 0:15 | install only what you need | the app's feature list with Install and Uninstall buttons, dimmed except a few rows | screen recording + spotlight |
| 0:17 | it's free | the same README, punched in on the one word | official page |
| 0:27 | "I covered this in an earlier video" | his channel page with that video's tile | own channel |
| 0:32 | laptop closed under a monitor, sleeps when unplugged | four desk shots: closed laptop, monitor, cable pulled | phone B-roll |
| 0:40 | the two switches | menu-bar panel wide, then punched in with one row lit at a time, cursor clicking | screen recording + spotlight |
| 0:48 | the built-in terminal command is not enough | a Terminal window with the command highlighted, then the monitor on the desk | screen recording + B-roll |
| 0:56 | options | punch-in on the options block | screen recording |
| 1:02 | another OS has a per-app mixer | that OS's sound flyout and mixer | other platform |
| 1:07 | the Mac has none, "until now" | two phrase cards, the first greyed | cards |
| 1:09 | his own use while editing | his editor's timeline, the mixer rows lit one by one, the music app, a waveform close-up, his animation code | screen recordings of real work |
| 1:32 | plugging in a mouse | a hand pushing a dongle into the Mac | phone B-roll |
| 1:35 | the scroll feels wrong | a well-known web page being scrolled | screen recording |
| 1:42 | mouse and trackpad are different things | top-down shot of the keyboard and trackpad | phone B-roll |
| 1:46 | one setting does both | System Settings, dimmed except the mouse rows | screen recording + spotlight |
| 1:48 | (silence after the rant) | colour bars for about 1.4 s | gag |
| 1:52 | the fix | the row lit, switch flipped; then cards with arrows and other OS logos | screen recording + cards |
| 2:08 | the screenshot editor | the editor in use: a scribble, a pixelate, stickers | screen recording |
| 2:16 | copying text from the screen | a selection dragged over text, then the text pasted into a note | screen recording |
| 2:32 | the Mac's own way to move a file | two Finder windows with the keys shown as plain text bottom-left | screen recording + key overlay |
| 2:36 | the app's shortcut | the settings pane with the "how to use" block lit | screen recording + spotlight |
| 2:56 | apps stay open after the window closes | the Dock, punched in, a red box around the still-running app, quit keys as text | screen recording + box |
| 3:06 | another OS does this better | that OS's close button, highlighted | other platform |
| 3:12 to 3:40 | stats, network, battery, disk, toggles | each panel scrolled once, one row lit when it is named, a speed test started live | screen recording, fast |
| 3:44 | keyboard lock for cleaning | the lock screen, then a keyboard close-up | screen recording + B-roll |
| 3:54 | launcher versus the system search | the app's launcher, then the system search doing the same query | screen recording |
| 4:02 to 4:24 | the rest of the lightning round | the list scrolled, each named row lit for 1 to 2 s, one window opened per tool at most | screen recording + spotlight |
| 4:24 | "there is more I haven't tried" | the feature list scrolling | screen recording |
| 4:34 | the missing feature | the other platform's window, then his editor's file dialog covering his work | other platform + screen recording |
| 4:44 | the nearest thing the app has | a file dragged to the shelf, then into the editor | screen recording |
| 4:58 | it keeps getting updates | the releases page scrolling | official page |

Three habits to copy:
1. A claim is on a real screen within about 2 s of being spoken.
2. "My own use" is shown with the user's real work on screen, not a staged demo.
3. Lightning-round tools get the cheapest proof that is still real: the row, lit, and at most one
   window.
