# References and lessons

## The reference Short
`input/shorts_ref/AQOpgz4NZ2eHQUfYh7Bh2CRDHB6iFHSmjomdO036QiiWvmPnMoJ1KnNfXCye5ZIJUbVViQA3youwrPVzAyiArHoPPuoXz54lYqhF7JY.mp4`.
It runs 8.7 s at 720×1280, 30 fps, −14.2 LUFS. The frame sheets are `sheets/ref-*-10fps.jpg`, ten frames per row
at 0.1 s steps.

| s | What happens |
|---|---|
| 0.0–0.6 | **Rack-focus dolly-in**: a blue studio, a lamp and a side table. The caricature of Steve Jobs (big head, small body, arms crossed) comes out of a heavy blur while the camera pushes in. |
| 0.4–1.6 | "EVERYONE ASSUMES" rises word by word in grey extruded caps. "STEVE JOBS" **drops letter by letter, partly behind his head** (depth layering). |
| 1.7 | Hard cut to a crimson velvet wall. A gilded frame starts small and the camera rushes at it. "MADE HIS" sits above, "FORTUNE FROM" in gold below. |
| 2.2–2.8 | Letters A, P, P type onto the portrait, then a **red ribbon sweeps in behind them** with the Apple logo. |
| 2.9–3.4 | The camera **pulls back into a tunnel of $100 bills** around the frame. |
| 3.5–4.6 | A **wooden sign drops on ropes**, swings, and gets "THAT'S", then "ACTUALLY", then **"WRONG" in red**, with a big sub boom. |
| 5.0–6.3 | A meadow: a **tombstone rises from a blurred foreground** (STEVE JOBS 1955–2011). "WHEN HE DIED" drops letter by letter. |
| 6.4–8.6 | The camera cranes up as a **bank-app phone rises from behind the tombstone**. "$350,000,000 → $1,000,000,000" counts up, with "NETWORTH OVER THAN $BILLION" in gold. |

**Its grammar:**
- Every shot has depth: foreground, subject and background move at different speeds.
- Every word arrives with motion blur.
- The camera never holds still.
- Every action has a sound.
- A dense bass bed, with a drop before the turn and a boom on it.

## Our rebuild: jensen-myth (v1 → v2, 2026-10-30)
- **v1** (`output/jensen-myth/`) was rated "40–50% of the original". Its weaknesses:
  - flat cards and one slow 2D push per scene
  - no head animation and no music bed
  - word times from whisper medium.en alone (up to 0.6 s off)
  - a 10 s scene with one look
- **v2** (`output/jensen-myth-v2/`, the benchmark): everything in the kit came from this build. Sheets:
  `sheets/jensen-v2-*.jpg`. Spectrogram: `sheets/jensen-v2-spectrogram.png`.

## Gotchas (each cost time once)
**Word timing**
- **ASR drift on the cloned voice.** medium.en had "wrong" at 5.32 s (really 4.92), "that's" at 14.36 (really
  14.76) and "dollars" at 24.65 (really 23.84, before the pause).
- Parakeet (`npx hyperframes models install parakeet`, about 10 min) was right in the middle of the script but
  wrong at the start ("Jensen" at 0.56, really 0.82). `align.py` fuses all three, and `--probe` settles the rest.
- **Parakeet folds numbers.** "sixteen billion dollars" becomes `$16 billion` (two tokens), so `align.py` aligns
  by text with difflib, never by index.

**Sound**
- **pedalboard `Limiter` adds makeup gain.** v2 came out at −9.7 LUFS and +1 dBTP. Master with ffmpeg
  `alimiter=...:level=disabled`.
- **Openverse timed out**, and BigSoundBank sits behind a Cloudflare challenge. Wikimedia Commons audio search
  (`filetype:audio`) works. Use only CC0/PD/CC BY (no SA, no NC). Synthesize what's missing; the 808 kit is synthetic
  by nature.

**Cutouts and rigs**
- **`hyperframes remove-background` is for people only.** For the GPU it removed the GPU. For objects, use
  GrabCut on the object's rectangle, then fill the largest contour:
  ```python
  cv2.grabCut(img, mask, rect, bg, fg, 6, cv2.GC_INIT_WITH_RECT)
  a = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
  cs, _ = cv2.findContours(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5))), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
  a = np.zeros_like(a); cv2.drawContours(a, [max(cs, key=cv2.contourArea)], -1, 255, -1)
  ```
  Run it with `uv run -q --with "opencv-python-headless<5" python -I script.py`.
- **OpenCV 5 dropped `CascadeClassifier`.** Pin `opencv-python-headless<5` for `rig.py`.
- **Rig the neck behind the collar.** A head scaled 1.42× spills over the jacket unless the collar layer sits on
  top of it. The first auto polygon cut too wide at the jaw and pulled collar points into the head; the cut now
  narrows to the jaw below the cheekbones.
- **A photo cropped at the thighs** shows its cut edge during a dolly-in. That's why the stage set has a podium.

**HyperFrames and the build**
- **Section ids can't start with a digit.** `querySelector("#01-…")` throws, so `assemble.py` prefixes `em-`.
- **One writer per transform.** A GSAP tween and a closed-form driver writing the same element flicker on
  backward seeks. The sign's drop is part of its pendulum driver for that reason.
- **Contrast check on exiting text.** A line fading out over a bright cone fails at the sampled frame. Exits are
  0.18 s, and they should finish before the next beat. Grain and vignette carry `data-layout-ignore`.
- **16:9 layouts.** Centred text under a money tunnel gets hidden, and long headlines overflow a narrow column.
  Column sets left-align, centred sets use the full width, and frame text sits at z 120. Timeline backgrounds
  widen with the item count.
- **Python 3.11 rejects backslashes inside f-string expressions.** Precompute the string.
- **A synthesized pad shorter than its release** breaks the envelope. The kit clamps attack and release to the
  note length.

**Mix (google-geothermal v1 → v2)**
- **One master compressor pumped the voice.** voice + music + fx went through a single compressor and limiter, so
  every boom, slam and zap pulled the voice down 3–6 dB (55 windows in v1). `sound.py` now keeps the voice on its own:
  the bed (music + fx) is ducked, low-cut under 150 Hz while he talks, compressed alone, and given only the headroom the
  voice leaves under the limiter ceiling. `qa.py` prints a **voice steadiness** line (1–4 kHz band vs the voice stem);
  v2 has 0 windows.

**Look (google-geothermal v1 → v2)**
- **Flat SVG diagrams rated 40%.** Same failure as Jensen v1: use real photos and satellite tiles on CSS-3D planes and
  cuboids (`map`, `block`, `globe`, `plant`), not vector cartoons.
- **Scaled layers go soft.** Chrome rasterises a transformed layer at its base size, so a 16–256× `scale()` zoom blurs.
  The map driver resizes each level's width/height instead.
- **Stacked translucent copies turn opaque.** The extruded state slab is 8 copies; keep their fill at ~0.1.
- **Bobblehead cut.** Auto mode took the shirt-collar wings with the head. Use a waist-up original (uncropped Commons
  file) and a hand `--poly` along the beard line with a short neck tube; clean background colour bleed with a strict
  hue mask (g/r > 0.78, b/r < 0.45) limited to a region, never a loose RGB threshold (it punched holes in the beard).
