---
name: otis-ref-exact-style
description: "Otis videos must copy the reziee refs' visual grammar exactly: small white captions, real screens with a highlight box, icon tiles; no blue, no home-made spec tables"
metadata:
  type: feedback
---

**NOTE 2026-12-05:** no opening music unless the user asks for it in that video; see [[rules-otis]].


User (2026-11-22, on m1-air-2027 review-v1): "quality is only 30% as I expected… captions not good at all, just follow exact styles [video_ref/reziee]… caption seems too big… don't use that blue color… jiggling animation is not same… feels slow, delayed by voice… spec comparing design is too basic".

**Why:** my first kit took liberties (176 px captions, blue accent, bounce, per-word voice timing, own spec table / bars / chip drawings). The user wants the refs' look, with only our B-roll and opening music added.

**How to apply** (measured on the refs, now in `kits/otis-kit` + `.claude/skills/otis-kit-skill/edit.md`):
- Captions: 96 px on 1080, white only, 3–6 words a line, words rise fast from a mask and cascade 0.085 s apart from the line's first spoken word. No colour accent, no bounce.
- Numbers/specs: the real window or page floating on the stage, dimmed, with a white glowing highlight box on the row (`hl`). Comparisons: rounded icon tiles on the dark gradient with a label under each. Never `specs` / `bars` / `chip`.
- Stock and product photos as small cards on the gradient, never full frame.
- Hardware videos: open on the garden cinematic shots under the Otis bed; prefer garden shots throughout; colour-grade all camera clips to one tone; no clips showing the user's face.
- Before building a whole video in a new look, show a 60 s sample (user chose this gate 11-22).
- Later notes the same day: blurred captions on only ~30% of lines, never over footage where the user is showing something, at most 5 words, key phrase only, a logo inside the line where it fits; heavy smooth blur behind them; app lists as the refs' orbit with the Apple logo tile in the centre; show the hand-held / finger-pointing clips on the lines about them; open with ~3.5 s of garden shots + music before the voice; music clearly audible then fading by ~25 s; voice: first sentence at 0.91 tempo, the rest 0.975.
- 4K finals on this Mac (little free disk): `build/render4k.py` in m1-air-2027 renders ~20 s parts with `OTIS_WINDOW` and joins them; the renderer's own --start/--end mode fails (2 GB plan cap).
- 11-23: the old "zoom only when unreadable" + slow drift rule is gone; reference motion wins (fast short moves, dead holds), and the phrase map comes before recording.
Related: [[otis-skill]], [[otis-channel]], [[edit-style-v2]].
- 11-23 CORRECTION (tracked): caption words DO spring (20% over, 4% under, no scale), 104 px pure white, hard-cut exit; "no bounce" above is wrong. User asked for a blue concentric-arc wallpaper: blue allowed in the wallpaper only.
- 11-23: the thin expanded glow word "looks so odd" → New York bold italic with a soft halo.
