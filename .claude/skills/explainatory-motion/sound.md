# Sound: the bed, the drops, the foley

`sound.py` builds everything from `build/events.json`, so every sound sits on its frame:
- a synthesized 808 trap bed
- a foley hit for every visual action
- the voice, ducking the bed

It masters to **−14 LUFS / −1.5 dBTP** in `assets/mix.wav` and writes stems to `build/stems/`. There is no
licensed music to clear: the bed is made fresh for every video.

## What the ref does (measured: `refs/sheets/ref-spectrogram.png`, 100 ms bands)
- **0.1–0.3 s:** a sub boom on the blur-in.
- **0.5–1.1 s:** the sub **drops out** (−30 dB) while the first words land.
- **1.3, 1.9 and 2.6 s:** a sub hit at each cut.
- **3.0–3.8 s:** the level pulls back. This is the **drop-down** before the turn.
- **3.9–4.8 s:** a huge sustained sub boom on "WRONG". This is the **boost up**.
- **5 s on:** a steady bass bed at about −15 dB, with whooshes and clicks on every action.
- **Totals:** −14.2 LUFS, LRA 3.7 LU (dense and loud).

jensen-myth-v2 reproduces this shape (`refs/sheets/jensen-v2-spectrogram.png`): dark holes at 4.2–4.8 and
20.6–22.8 s, a full-spectrum burst on each reveal.

## The bed
- **808 kit, all synthesized:**
  - kick: a sine sweep from 158 to 48 Hz plus a click
  - 808: a saturated sine with a pitch drop and glides into bar 4
  - clap: three burst noise slaps plus a tail
  - hats: six-oscillator metallic hats, with rolls on odd bars
  - pad: a detuned-saw minor pad
  - bell: an FM motif
- **Tempo:** 137.14 BPM by default. The grid **re-anchors on every reveal**, so each boom lands on a downbeat.
- **Key:** F minor. The progression and bell motif rotate per section (four sets), so long videos don't loop
  audibly.

| Style | What plays | When |
|---|---|---|
| `intro` | filtered hats + pad | first scene of a Short (until the first cut) |
| `full` | kick, 808, clap, hats with rolls, pad, bells | Short base |
| `calm` | kick, softer 808, clap, 8th hats, pad (no bells) | long-form base between reveals |
| `boost` | 16th hats, open hats, bells, full 808 | after every reveal (Short: until the next change; long: 4 bars) |
| `low` | filtered kick + 808, pad | questions, setups (`"music": [["low", "so"]]`) |
| `drop` | tape-stop, then a filtered pad only | automatically between a reveal's `from` and `at` |
| `stop` | pad only | (manual) |

**A reveal** (`"reveal": {"at": "<word>", "from": "<phrase>"}` on a scene) does all of this:
1. The beat tape-stops into the drop at `from`.
2. A riser and a reverse cymbal build into `at`.
3. On `at`: a layered boom (synth sub drop + the sonic-boom sample) and the beat returns in `boost`.
4. Keep the drop at **0.6–2.6 s**. Shorter doesn't register, and longer loses the viewer.

## Foley (events → sounds; `sound.py` FX block)
| Event (emitted by) | Sound |
|---|---|
| `open` (frame 0) | sub boom + air whoosh |
| `cut` (scene start, by camera leg) | whip → whoosh · dolly/rush → whoosh + thump · drop-in → rising whoosh |
| `rise` (each rising word) | a soft air-swish, panned |
| `drop` (each letter) | a wooden tock at a random pitch |
| `slam` | boom + sonic boom + bass impact + crash |
| `count` / `land` | rising ticks, then a thump on the landing |
| `riffle` (money tunnel), `rain` | paper riffle (synth) |
| `sign` / `sign_land` | swish + pitch-fall, then a wood thunk + rope creak |
| `brick` (each stacked brick) | a thump that rises in pitch + a paper slap |
| `ladder` / `boom_small` (multiplier) | rising tone ticks 1..n, then a boom |
| `flip`, `scan`, `snip`, `tear` | paper flip, laser sweep + ticks, scissors, paper tear + fall |
| `phone_up` / `ticks` / `cash` / `phone_down` | whoosh / accelerating ticks / cash register + sparkle / fall |
| `boing` (bob, tilt, "?") | a cartoon spring (turn off with `"boing": false`) |
| `cta`, `typing`, `pop`, `card`, `marker`, `rise_tone` | reverse cymbal + boom, keys, pops, whoosh + thump, highlighter laser, rising tone |

The kit's sample library is `src/hyperframes/kits/explainatory-motion/sfx/` (credits in its `CREDITS.md`; credit
the CC BY sonic boom in the description). Everything else is synthesized.

## `build/sound.json` (all optional)
```json
{"bpm": 137.14, "base": "full", "intro": true, "boost_bars": 4, "music_db": -9, "fx_db": 0, "key": 0, "boing": true}
```
- `music_db`: the bed level against the voice in speech, after ducking (−9 dB is the default; −12 is calmer).
- `fx_db`: shifts all foley.
- `key`: transposes the bed in semitones.
- `base`: overrides the default (`full` for Shorts, `calm` for long-form).

## Mix rules
- The voice is always on top. Ducking is 0.55 depth from a 10 ms / 180 ms envelope follower. In the speech band
  the bed sits more than 20 dB under the voice.
- The master chain is a glue compressor (−16 dB, 2.5:1), then gain to −14 LUFS, then ffmpeg `alimiter`
  (limit −1.6 dB, `level=disabled`).
  **Never** use pedalboard's `Limiter` as the master. It adds automatic makeup gain: v2 came out at −9.7 LUFS and
  +1 dBTP.
- Check with `qa.py` (loudness, peak, and a drop → boost found at every reveal), and listen to `build/stems/`
  when something sounds off.

## Real recorded foley (google-geothermal-v3)
The bed, reveal drops/booms, letter tocks and counters stay synthesized. Foley moments get real recordings:
1. `python3 src/hyperframes/kits/explainatory-motion/openverse.py <type> "<query>" --n 4 --max-dur 1.5` fills the shared
   library `src/assets/sfx-library/` (CC0 / CC BY only; catalog.csv + CREDITS.md). Check titles: searches return word
   pronunciations and gunshots too - delete misses from the folder, catalog.csv and CREDITS.md.
2. Render once with the synth foley (`<slug>-synth.mp4`), then `python3 src/hyperframes/kits/explainatory-motion/realcues.py <project>`
   writes `build/real/events.json` (typed cues) and prints `real_types`.
3. real-sfx skill (`.claude/skills/real-sfx`, library registered in its config.json): `build_index.py`, then
   `from_cues.py build/real/events.json --video <synth render> --out build/real/cues.json --ui library --map '<ids for crack/steam/zap/drill/water/thump>'`
   (look the ids up by folder in `library_index.json`; they change on every re-index), `mix.py ... --plan`, `mix.py`, `critique.py`.
   Its "list from another cut" sync warning is a false alarm here (our thumps are landings, not cuts).
4. `build/sound.json`: `{"real_fx": "build/real/result/film_sfx_sfx_track.wav", "real_types": [...]}` - sound.py mutes
   those synth types and adds the dry real track to the fx stem, so the voice protection still applies. Re-run
   sound.py and remux the audio onto the synth render (`ffmpeg -map 0:v -map 1:a -c:v copy`): no re-render needed.
