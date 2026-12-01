# otis: capture

Privacy, notifications, file names, asking before recording: `.claude/skills/paper-mode/capture.md` §1–2 apply in full (its crop and dock rows don't: Otis takes are whole-desktop). Recording starts after the script **and the phrase map** are approved; the list is `config/shots.md` (from `beats.py --takes`).

## Set-up
- **Whole desktop, native resolution, 60 fps.** The camera lives in the edit and needs the pixels (it goes to ×3).
- Our blue wallpaper: `videos/otis-ref-match/assets/wallpaper/otis-blue-3840x2400.png` (or `otis-blue-dark`). **Apps in dark mode**: dark windows on the light blue match the references and read better under captions. Nothing on the desktop. Dock hidden unless it is the subject.
- The window is large (55–70% of the width), centred, clear of every edge.
- Same window size and place for every take of one feature, so two takes cut together.
- Menu bar: only what a line needs (battery, clock, RAM). If a line uses the clock or a read-out, stage it. Never fake a number that is a factual claim.
- Text at a size readable at 320 px.
- No zooming, click rings or cursor effects in the recorder.

## Cursor
- Move once, straight, unhurried; **stop for half a second before every click**; don't circle or wander.
- The cursor arrives before the word and clicks on it. Read the line aloud while recording.
- Park it out of the way when it has no job.

## Takes
- One action per take; a second of stillness at each end. Record each twice.
- **Record the annoyance and the fix with the same framing**: the fix cuts back to the annoyance shot.
- Let windows open through the OS's own animation on camera (un-minimise, Spotlight): it is a free entrance.
- Type jokes live and slowly enough to read (about 8 characters a second).
- Vendor pages: a full-page still, 2880 px wide or more, for boxes.
- The other OS: a real capture, with its source noted.
- Icons: 1024 px from the app bundle.

## On delivery
Name files as in the map. For each: `ffprobe` (size, 60 fps), a frame every 2 s, the window rect for `crop`, the rects for `spot` / `hl`, and anything private. A private take is re-recorded, not blurred.
