# Sound: voice, bed, clip audio, real SFX

`build/mix.py` writes `<project>/assets/audio/{voiceover,music,sfx,mix}.wav` and `sfx-cues.json` from
`build/timeline.json`. `build/mux.py` puts the mix under the joined video at −14 LUFS.

## What M1 shipped (copy these levels)
| layer | where it's set | M1 value |
|---|---|---|
| Voice | the takes from `voice.py`, time-stretched by `voice.rate` | full level, one take per group (never re-record for pace) |
| Music bed | video.json `"music": {"file", "gain"}` | `lightless-dawn`, gain 0.11, looped, faded at the end, ducked to 0 under every quote clip |
| Quote clips | automatic for `kind: "clip"` | RMS-matched to the narration ×1.05 |
| Footage's own sound | shot `"audio": {"gain", "tail", "fin", "fout"}` | lid-opening foley 0.55; game audio under narration 0.3 |
| Recorded SFX | shot `"sfx": [{"file", "at", "gain", "in", "tail", "fin", "fout", "duck"}]` | one jet flyover on the jet meme, 0.55, ducking the bed to 0.45 |
| Whoosh | video.json `"whoosh": {"file", "gain", "kinds"}` | a soft whoosh at 0.05, high-passed, 0.1 s before every `three` shot |

Field meanings: `at` = seconds after the shot starts (negative = before the cut); `in` = seconds into the source
file; `tail` = extra seconds after the shot ends; `fin`/`fout` = fade lengths; `duck` = music gain while the sound
plays. An SFX `file` is looked up first in `videos/<slug>/assets/sfx/`, then as a repo-relative path.

## Rules
- **Sparse and real.** Pick real recordings with the `real-sfx` skill (CC0 or own library). Never synthesize.
  Avoid bright repeated ticks, pings, sparkles and creaks: the user finds them harsh. Soft foley that belongs to the
  picture (a lid, a fan, a crowd) and quiet whooshes are fine.
- **Music** is one calm instrumental bed (CC BY with a credit line is fine) under the narration, never louder than
  about 0.12, and out under quote clips. Credit it in `CREDITS.md` and `upload.txt`.
- **Own footage** keeps its sound only when that sound is the proof (a fan you can't hear, a click, a game) and
  stays under the voice (0.2–0.35); a solo moment between sentences can go to ~0.55.
- **Event footage** (`kind: "event"`) is always muted. Only quote clips carry the company's audio.
- **Listen** to the mix around every clip, SFX and footage-audio cue (sfx-cues.json lists the times) before muxing.

## Mux
```
.venv/bin/python src/hyperframes/kits/3d-story-kit/build/mux.py src/hyperframes/videos/<slug> --name full
```
`loudnorm=I=-14:TP=-1.5:LRA=11`, AAC 192k, written to `videos/<slug>/<slug>.mp4`. It prints ffprobe, the
measured loudness and the thumbnail md5 so you can confirm the thumbnail wasn't touched.
