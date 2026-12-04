# QA: review, captions, delivery checks, upload kit

Paths: `K=src/hyperframes/kits/3d-story-kit`, `P=src/hyperframes/videos/<slug>`, `D=videos/<slug>`. Run everything
from the repo root; `python` below means `.venv/bin/python`. Heavy jobs (voice, cut, Whisper) run **one at a time**; the 8 GB Mac
overheats with parallel ones. When a long render starts, paste `src/tools/render-progress.sh <log>` in chat so the
user can watch it.

## 1. After timing (before any render)
`python $K/build/timing.py $P` must print no errors: every anchor found once, no shot under 0.45 s, no clip cut
short, no repeated visual. Read the printed shot list against the script once.

## 2. Look sample (GATE)
`python $K/build/cut.py $P --name sample --until 60` cuts the first ~60 s. Then `mix.py $P` and
`mux.py $P --name sample` write `$D/iterations/sample.mp4` with sound (only `--name full` writes the delivery MP4).
Send that to the user. Build the rest only after they approve the look.

## 3. Per-shot review (every full cut)
```
python $K/build/cut.py $P --name full                    # all pieces, then the join -> $D/iterations/full-video.mp4
python $K/build/review.py $P $D/iterations/full-video.mp4 $D/iterations/review.jpg
```
`review.py` writes one tile per shot (40 per sheet: `review.jpg`, `review-2.jpg`…) and prints each shot's start, kind
and anchor. Read every tile against its anchor line. For each tile ask:
- Does the picture show exactly what this line says? (not a near miss, not decoration)
- Is the hero big and sharp, are the labels inside the frame, is nothing covering it, is it not washed out?
- Is anything private visible (names, serials, emails, notifications, reflections)?
- Has this picture, camera move or object reveal appeared before?
Fix in `shots.py` / `modes.js`, then re-cut only what changed: `cut.py $P --name full --redo <section-NN>,<…>`
(piece names = section id + two-digit shot index, as `cut.py` prints them). Re-run the join without `--redo` if pieces are missing.
For a 3D fix, check stills first (three.md, "The still loop").

## 4. Mix, mux, loudness
`python $K/build/mix.py $P`, then `python $K/build/mux.py $P --name full`. Want: 3840x2160, 30 fps, duration equal
to the timeline, integrated loudness −14 ±0.5 LUFS, true peak ≤ −1.5 dBTP. Listen around each cue in
`$P/assets/audio/sfx-cues.json`.

## 5. Transcript vs script, then captions
```
ffmpeg -i $D/<slug>.mp4 -ar 16000 -ac 1 /tmp/final16k.wav
whisper-cli -m ~/.cache/hyperframes/whisper/models/ggml-medium.en.bin -f /tmp/final16k.wav -t 4 -np -oj -of $D/iterations/transcript
python $K/build/captions.py $P
```
Diff the transcript text with the script (words only). Every gap is a mispronunciation, a clipped take or a clip edge:
fix the voice (`say` map, re-voice only that group) rather than the captions. Then add caption-only fixes for words
Whisper mishears (names, product names, "GB") to video.json `caption_fixes`, re-run `captions.py`, and read the SRT
once from top to bottom. The SRT goes to `$D/<slug>.en.srt`.

## 6. Upload kit (`$D/upload.txt`)
Title, a 2–3 sentence description in the voice of the script, chapters, sources (every page shown, with its URL),
clip sources, and the CC BY credits (models, memes, photos, music). M1's `videos/m1-air-still-good/upload.txt` is the
template. Chapters: first at 00:00, at least 3, each ≥ 10 s, taken from `CHAPTERS` and the timeline starts (rounded
down to the second). Then grab one frame at each chapter time and check it opens on that chapter's first picture.
No AI or synthetic-voice disclosure; leave the "altered content" box unticked.

## 7. Before you say "done"
- The thumbnail is made separately. If one exists, its md5 must not change (`mux.py` prints it).
- One ffprobe and one loudness line in the report, plus the paths of the MP4, SRT and upload.txt.
- Say what you did not check (for example, "did not listen to the whole mix").
- **GATE: the user watches the whole video.** Apply their notes with `--redo`, never with a full re-render.
