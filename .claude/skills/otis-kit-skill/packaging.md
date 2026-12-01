# otis: packaging

Evidence: `refs/README.md` ("Packaging"), `refs/thumbs/`. House rules that still apply: research similar videos first
(rank by views ÷ channel median), and **name one thumbnail to upload; never suggest an A/B test.**

## 1. Thumbnail
One glossy object dead centre, a fine grid with one blue glow behind it, real app icons, lots of empty space, at most four words.

```bash
python3 src/hyperframes/kits/otis-kit/thumb.py <slug> --layout dock|hero|mark --hero <png> [--icons ...] [--text "..."] [--light] [--invert] [--cursor] [--name thumbnail-1]
```
It writes `src/hyperframes/thumbnails/<slug>/<name>.html` (nudge by hand, re-run to re-shoot) and `videos/<slug>/thumbnails/<name>.png` (3840×2160).
Copy the chosen one to `videos/<slug>/thumbnail.png`.

| Layout | Picture | Use for | Text |
|---|---|---|---|
| `mark` | one big object (the OS logo, a device), optional small dock below | broad OS / tips videos. The study's best performer was this shape with **no text**. | none, or 2 words |
| `hero` | the app's icon centre, the apps it replaces on dotted lines around it | "one app replaces these" | 2–3 words, the number is the accent |
| `dock` | a glass dock, the hero icon popped up, optional cursor on it | an app among familiar apps; a browser among browsers | 2–4 words |

Rules:
- Icons are real 1024 px app icons (from the app bundle), never screenshots. Up to 6 satellites, up to 5 in a dock.
- Text: at most 4 words, lowercase, one `*accent*` word, a claim the title does not repeat. If the object already says it, use no text.
- Dark page by default; `--light` when the hero icon is dark. `--invert` turns a black one-colour logo light on the dark page.
- Nothing in the bottom-right corner (the duration badge sits there).
- Never: their words ("only weighs…", "this app does everything."), a hand-drawn arrow, their arcs, a yellow accent.
- The user's taste from the first Otis thumbnail still stands: real cutouts over vector drawings, no glyph clutter, Mac-native details (dock magnification, the real cursor).
- Check it at 320 px wide before calling it done: the object and the words must both read.

## 2. Title
40–50 characters, no app name, no "review". The three shapes and when each wins are in `script.md` §1.
The title and the thumbnail text must not say the same thing: one names the promise, the other the proof.
Give 3 titles, name the one to use.

## 3. Description
```
<1–2 sentences: what the video shows, written with the phrases people search>

🔗 Mentioned in this video:
• <App> (<free / price>): <official link>

⏱️ Chapters:
0:00 <2–4 words>
...   (8–10 chapters, named by feature, the first one names the problem)

<optional: 4–6 plain search phrases, one per line>
```
No AI-voice disclosure line: the narration is the user's own cloned voice, and the "altered/synthetic content" box stays unticked.

## 4. Tags
8–15: two broad ("mac", "macOS"), the category ("mac apps", "mac tips and tricks"), the app's name and common misspellings, then 3–5 feature searches ("per app volume mac", "mac window switcher").

## 5. Upload kit
`videos/<slug>/upload.txt`: chosen title, 2 alternates, description, tags, chapters, the thumbnail's file name. Publish 7:30 PM IST on a weekday evening.
