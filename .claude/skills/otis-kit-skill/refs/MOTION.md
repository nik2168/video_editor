# How the references move (measured 2026-11-23, 60 fps)

`top1` = How the Top 1%…, `browser` = This Mac Browser…, `notch` = The Only macOS Utility….
**[tracked]** = feature tracking, frame to frame · **[counted]** = read off 60 fps frames · **[seen]** = 15 fps strip · **[guess]**.
Strips with timecodes: `refs/motion/*.jpg`. The kit's v2 (`otis.json` `"v": 2`) uses these numbers.

## The law
**Move fast, then stop dead.** A camera move lasts 0.3–0.45 s. Between moves the camera is perfectly still [tracked: scale 1.00 for 1–3 s at a time]; the cursor and the UI carry the hold. There is no slow drift on recordings. Our old 3.5% drift and 0.75 s `power3` moves were wrong.

## The moves
| Move | Numbers | Where | Strip | Kit |
|---|---|---|---|---|
| **Push in** | 0.30 s, ×1.91, near-linear with soft ends (≈ `sine.inOut`); blurred in the middle, sharp at both ends [tracked] | top1 43.9 | push-and-whip | `cam` |
| **Whip** (pan at the same zoom) | 0.35–0.45 s across 25–39% of the frame, heavy smear [tracked] | top1 44.9 | push-and-whip | `cam` to another rect |
| **Pull out to the laptop** | 0.40 s, ×0.52 [tracked] | browser 5.3 | laptop-pull-push-spot | `device` + `"full"` |
| **Push to a corner of the laptop** | 0.40 s, ×2.6, diagonal; the corner lands off-centre with black beyond the lid [tracked] | browser 6.7 | laptop-pull-push-spot | `cam` + `anchor` |
| **Window settle** (a new app arrives) | hard cut, then the whole desktop scales ×1.16 in 0.36 s, `sine.out` [tracked]. Kit: ×1.12 | browser 4.0 | window-settle | `"in": "settle"` |
| **Genie entrance** | the window un-minimises from the dock; it is in the recording, not the edit [seen] | top1 56.2 | – | record it |
| **Spotlight** | whole frame (stage too) to about 23% brightness in 0.45 s, soft edge, **with** a ×1.10 push over the same 0.45 s [tracked] | notch 68.3 | spot-with-push | `spot` |
| **Page highlight** | page at about 23%; a feathered (about 40 px) undimmed box on the phrase. To the next phrase the box stays near the same place on screen and the **page whips under it** in about 0.35 s [counted] | browser 26.7–37 | page-highlight | `hl` + `hl_zoom` |
| **Keycaps** | blur over 0.35 s; keys scale in from about 0.4 in 0.2 s, 0.09 s apart; each turns solid white **on its spoken word** with a small dip [counted]. Key 9% of the frame wide, gap 2%, no "+" between | browser 68.9 | keycaps | `over` keys |
| **Caption over the recording** | the frame blurs in about 0.15 s as the first word rises; white text [counted] | top1 41.9 | caption-over-blur | `over` cap |
| **Caption word, void or blur** | a damped spring out of a mask that hugs the line: +20% past rest, −4%, settle; half-swing 0.14 s (top1), 0.23 (browser), 0.37 (notch); pure white and sharp from the first frame; words 0.07–0.17 s apart; the line leaves on a hard cut [tracked] | browser 25.2, top1 34.3, notch 101 | caption-lines | `cap`, `"pace"` |
| **Caption word, gradient** | no spring: fades up about 24 px in 0.2 s [counted] | notch 69.5 | caption-lines | `cap` on `grad` |
| **Glow word** | hairline, expanded letters in a wide soft halo; appears at once while the rest of the line slides over in 0.15–0.2 s [counted] | notch 79.0 | glow-word | `_word_` (ours: bold serif italic, user 11-23) |
| **Icon row** | icons 17% of the frame wide, 30% apart. Pan to one: 0.6–0.7 s, fast off the mark and a long tail, sideways smear, ×1.2–1.55 [tracked] | browser 1.9, 2.7, 9.1 | icon-pan-and-blur | `icons` + `focus` |
| **Icons to caption** | the row blurs to mush in 0.25 s while the punch word rises over it [counted] | browser 3.0 | icon-pan-and-blur | `icons` + `over` |
| **Icon chain** | a dolly past floating icons: size = 384 px ÷ distance, 1.5 apart, next two off to the right; travel is a logistic curve around the cue (τ 0.105 s in, 0.145 s out); the old icon leaves past the frame edge; the last one stops dead [tracked] | top1 26.5–32.3 | icon-chain | `icons` + `chain` |
| **Tilt gag** | whole desktop tilts about 8–10° and loses its colour in 0.35 s, then holds still [seen] | top1 14.8 | tilt-and-compare | `cam` + `tilt` |
| **Other-OS compare** | a screenshot grows steadily on black with a slight tilt, about 1 s [seen] | top1 15.8 | tilt-and-compare | `float` on `void` |
| **Orbit** | satellites out in 0.8 s, then they turn slowly and speed up [seen] | notch 46 | orbit | `icons` + `hero` |
| **Logo arrival** | up from below, turning about 70° to flat, past it by 5°, settles; 0.5 s [seen] | browser 22.2 | meme-and-logo | `icons` (one) |
| **Meme** | hard cut in on one frame, hard cut out, no entrance [counted]. 42% wide here, 25–35% elsewhere | browser 21.1 | meme-and-logo | `meme` |

## Framing
- The stage and the window are one picture: they scale together. At ×2 the subject is often **off-centre**, because the shot stops at the desktop's edge (top1 45–50). The kit clamps the same way.
- A pushed-in shot still shows a slice of wallpaper on one side more often than not.
- The cursor enters the frame before the thing it clicks is named, stops, then clicks on the word.

## Not matched, on purpose or for now
- Pans smear along their direction as in the references; zooms get a light even blur, theirs is radial.
- The wallpaper, the mascot's hands, the hand-drawn arrow labels and the gradient are theirs. Not copied.
