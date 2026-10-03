# video_editor — Code Nik YouTube workspace

HyperFrames turns HTML + GSAP into MP4 (runs via `npx`, no install). Docs: https://hyperframes.heygen.com

```
video_editor/
├── input/<slug>/                raw files you drop in (voiceover, screenshots, recordings)
├── output/<slug>/               deliverables: <slug>.mp4, <slug>.upload.txt, thumbnail-*.jpg, archive/
├── src/
│   ├── hyperframes/
│   │   ├── templates/           youtube-16x9/, shorts-9x16/  (clean starters)
│   │   ├── videos/<slug>/       one self-contained HyperFrames project per video
│   │   ├── thumbnails/<slug>/   vertical/, landscape/ (static HyperFrames compositions)
│   │   ├── kit/                 local music, sfx, footage, and parked voiceovers (not in git)
│   │   └── branding/rushborn/   second channel's brand kit (build.mjs → logo/, banner/; export.sh → output/rushborn-brand/)
├── voices/                      voice library for cloning: <name>.wav (5–15 s) + .txt transcript + .json defaults
├── tools/                       engine-agnostic helpers
│   ├── voice/clone.py           clone a voice (Chatterbox / Qwen Base) → output/voice-tests/
│   ├── tts-playground/          local TTS playground (Kokoro, Qwen, Qwen Clone, Chatterbox)
│   ├── kokoro/                  Kokoro v1.0 ONNX weights
│   └── voice-clean.sh, master-loudness.sh, deep-filter, enhance-setup.sh   (audio)
├── Makefile                     one-command entry points (`make help`)
└── pyproject.toml, uv.lock      the Python env (uv → .venv/)
```

The same **slug** (kebab-case, e.g. `claude-mods-short`) names a video everywhere: `input/<slug>`, `src/hyperframes/videos/<slug>` and `output/<slug>`.

## Videos
| Slug | Format | Status |
|---|---|---|
| `claude-mods-short` | Short 1080×1920, 34.9 s | Claude palette; real captures of Anthropic's mods post + validated demo mod `env-guard`; `build/build.mjs` regenerates `compositions/zone.html`. `claude-mods-short-kokoro` is the same cut with a local voice. |

## New video checklist
1. Drop the raw files in `input/<slug>/`.
2. Clean the voice: `tools/voice-clean.sh input/<slug>/voiceover.m4a <assets dir>`. This gives you `-tight.wav` (transcribe it; its timings drive the edit) and `-clean.wav`. Add `--enhance` for the best voice (≈5 min per minute of audio on CPU). Word timings: `npx hyperframes transcribe <tight.wav>`.
3. Build: `cp -R src/hyperframes/templates/shorts-9x16 src/hyperframes/videos/<slug>`, then ask Claude with `/hyperframes`.
4. Render into `output/<slug>/`, then master: `tools/master-loudness.sh <render.mp4> output/<slug>/<slug>.mp4` (−14 LUFS / −1 dBTP).
5. Add the thumbnail and `<slug>.upload.txt` (title, description, tags, pinned comment) to `output/<slug>/`.

## Commands
**HyperFrames**: run these inside `src/hyperframes/videos/<slug>/`.
```bash
npm run dev                         # studio preview
npx hyperframes check               # lint + runtime + layout + contrast
npx hyperframes snapshot --at 1,5   # PNG key frames
npx hyperframes render -q delivery -o ../../../../output/<slug>/<slug>-premaster.mp4
npx hyperframes transcribe <wav>    # word timings (whisper-cpp)
```

**Audio tools** (`tools/`):
| Tool | Does |
|---|---|
| `voice-clean.sh <in> <outdir> [--no-tighten] [--enhance] [--studio]` | DeepFilterNet denoise on the raw take, tighten pauses, optional AI speech restoration (`--enhance`, Resemble Enhance), de-ess, −16 LUFS; `--studio` bakes in the EQ/compressor chain. |
| `master-loudness.sh <in.mp4> <out.mp4>` | Two-pass loudnorm to −14 LUFS / −1 dBTP, video stream copied. |
| `deep-filter` | DeepFilterNet 0.5.6 binary (Apple Silicon). |
| `enhance-setup.sh` | One-time install of Resemble Enhance into `tools/.venv-enhance` (PyTorch + 713 MB model). |

## Voices & TTS (Python, uv)
All Python runs in one uv env (`.venv/`, Python 3.11, pinned `mlx-audio` 0.5.7 + `kokoro-onnx` 0.6.1). Models live in the Hugging Face cache and run offline.
```bash
make setup                         # uv sync + check every model is downloaded (make models fetches missing ones)
make playground                    # TTS playground at http://127.0.0.1:8000 (stops an old one first)
make voices                        # list voices/
make clone VOICE=elevenlabs MODEL=chatterbox TEXT="Hello there." PLAY=1
make clone VOICE=~/Downloads/someone.mp4 MODEL=qwen TEXT_FILE=input/<slug>/script.txt
```
- `VOICE` is a name in `voices/` or any audio/video file. A file is cut to ≤15 s at a pause, transcribed with whisper and saved to `voices/`, so the playground can use it too. Uploads in the playground are transcribed the same way.
- `MODEL=chatterbox` (Chatterbox Turbo) or `qwen` (Qwen3-TTS Base, in-context: it uses the clip's transcript). `TEMP`, `SEED`, `NAME` are optional; per-voice defaults live in `voices/<name>.json`.
- Kokoro can't clone; it has 54 preset voices. Qwen CustomVoice has 9 preset speakers plus style instructions.
- `elevenlabs` is the ElevenLabs Brian voice from `claude-mods-short`. Chatterbox at t 0.8 is the approved match (`voices/samples/elevenlabs-chatterbox-t0.8.wav`). `nikhils-personal-voice` is your own recording (shown as Nikhil's Personal Voice). `fireship` is the Fireship reference clip.
- `hyperframes tts` needs `HYPERFRAMES_PYTHON=.venv/bin/python`. The machine has 8 GB, so run one big model at a time (stop the playground before `make clone`).

## Brand (Code Nik)
- **Colors:** bg `#08100d`, panel `#0d1714`, text `#ecf6f1`, muted `#9db3a8`, accent mint `#62e3a5`, alert `#ff5468`.
- **Type:** Archivo Black (display) and JetBrains Mono (code/kickers).
- **Shorts safe zone:** captions in the band x 130–950, y 1160–1410. Keep the bottom ~20% and the right icon column clear.

## Claude Code skills
Skills live in `~/.claude/skills`:
- **HyperFrames:** `/hyperframes`, `hyperframes-*`, `media-use`. Update with `npx hyperframes skills update`.

## Licences
- HyperFrames: Apache-2.0.
