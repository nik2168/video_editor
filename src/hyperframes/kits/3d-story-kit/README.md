# 3d-story-kit

Shared code for 3D story documentary-explainers (16:9, 4K30, 6–10 min): realistic Three.js objects on studio sets,
real source pages with highlighted lines, official clips with datelines, own footage as proof, keyed memes, phrase
and data cards. The craft and the workflow live in the skill: **`.claude/skills/3d-story-skill/SKILL.md`**. Read it
first. The approved reference is `examples/m1-air-still-good/`.

## Start a video
```
python3 src/hyperframes/kits/3d-story-kit/new.py <slug> --title "…" --voice <voice in src/assets/voices> [--recordings <dir>]
```
That creates:
```
src/hyperframes/videos/<slug>/          the editable project (only what is unique to this video)
  build/video.json                      paths, voice, rate, music, whoosh, leads/tails, caption fixes
  build/shots.py                        SHOTS (anchor -> spec), CLIP_META, CHAPTERS
  film/scene.html                       boot({ MODES }) page; leave as is
  film/modes.js                         this video's 3D scenes
  film/kit -> kits/3d-story-kit/film    symlink: shared browser code
  assets/lib -> kits/3d-kit/assets/lib  symlink: three r187
  assets/delivery -> videos/<slug>/assets
  assets/three/models/                  optimized .glb models
  assets/voice/ assets/audio/ assets/video/   voice takes, mix stems, masked footage copies
videos/<slug>/                          deliverables and sources
  script.txt  <slug>.mp4  <slug>.en.srt  upload.txt  thumbnail.jpg
  assets/{clips,evidence,memes,img,sfx,models-raw}/   config/{evidence.json,clips.md,memes.md,models.md,sources.md,CREDITS.md}
  iterations/                           cut pieces, joined videos, review sheets, transcripts
```

## Commands (repo root; P = src/hyperframes/videos/<slug>, K = src/hyperframes/kits/3d-story-kit)
| step | command |
|---|---|
| voice takes | `.venv/bin/python $K/build/voice.py $P` |
| timeline (checks anchors, gaps, repeats) | `.venv/bin/python $K/build/timing.py $P` |
| one still of a shot | `node $K/build/render.cjs $P still '<spec json>' /tmp/x.jpg 1.5 4` |
| all card kinds on one sheet | `.venv/bin/python $K/build/gallery.py $P sheet.jpg` |
| source page capture + line boxes | `node $K/build/evidence.cjs $P <url> "<exact phrase>" <name>.png [--date "…"]` |
| cut pieces and join | `.venv/bin/python $K/build/cut.py $P --name sample --until 60` / `--name full` / `--redo a-03,b-07` |
| contact sheet, one tile per shot | `.venv/bin/python $K/build/review.py $P <video.mp4> <sheet.jpg>` |
| mix | `.venv/bin/python $K/build/mix.py $P` |
| mux at −14 LUFS | `.venv/bin/python $K/build/mux.py $P --name full` (other names write to iterations/) |
| captions from a Whisper JSON | `.venv/bin/python $K/build/captions.py $P` |

Every script takes the project folder first and reads `build/video.json` through `build/project.py`.

## Files
| file | what |
|---|---|
| `build/project.py` | loads video.json and shots.py; paths, voice settings, `source(spec)`, `timeline()` |
| `build/voice.py` | Qwen3-TTS 0.6B clone, one take per ~170-char group, `say` pronunciation map |
| `build/timing.py` | anchors → `build/timeline.json`, quote-clip holes, uniqueness checks |
| `build/cut.py` | ffmpeg for footage and memes, `render.cjs` for graphic kinds; pieces in `iterations/cut/` |
| `build/render.cjs` | headless Chrome (via `kits/3d-kit/page.cjs`) frame-by-frame renderer for `film/scene.html` |
| `build/mix.py` `mux.py` `captions.py` `review.py` `gallery.py` `evidence.cjs` | as in the table above |
| `film/kinds.js` | `boot()`; the three / page / photo / phrase / overlay kinds and chrome (tag, cap, src, dateline, marks) |
| `film/cards.js` | 12 data cards; `gallery.json` has a tested spec for each, `gallery.jpg` shows them |
| `film/studio.js` | renderer, dark/light studio sets, `model()`, `fit()`, `glide()`, `thermal()` |
| `film/lib3d.js` | 3D helpers: `beat`, `slab`, `textTex`, `pins`, `world`, `glowMat`, `instr`, mesh surgery, `spinner`/`rotor` |
| `film/ui.js` `film.css` `three.css` `fonts/` | marker ink, styles, Anton / Antonio / Special Elite / Permanent Marker … |
| `template/` | what `new.py` copies |
| `examples/m1-air-still-good/` | the approved film's script, shots, video.json, 12 modes, credits, review sheets (read-only) |

## Changing the kit
Add options that keep the current behaviour as the default. After a change to `build/` or `film/`, scaffold a
parity project with `new.py <tmp-slug> --from-example m1-air-still-good`, point its video.json at the M1 delivery,
re-cut a few pieces with `cut.py --redo` and compare them with `videos/m1-air-still-good/iterations/cut/` (ffmpeg
`psnr`, expect ≥ 50 dB), then delete the parity project.
