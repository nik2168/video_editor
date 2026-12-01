"""One-take voice: videos/<slug>/script.voice.txt as ONE line, ONE generate call (user rule: never re-record groups).
  sh heavy.sh .venv/bin/python src/hyperframes/kits/3d-kit/voice.py <slug>      VOICE=nikhil (own clone, default), mark (Mark clone) or a Qwen speaker, or kokoro:am_michael (SPEED=); SEED=, REP=
Writes videos/<slug>/assets/voice/voice.wav + timing.json."""
import sys
import json, os, time, wave
os.environ.setdefault("HF_HUB_OFFLINE", "1")   # never download models from here
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
HERE = ROOT / "videos" / sys.argv[1]
OUT = HERE / "assets" / "voice"
VOICE = os.environ.get("VOICE", "nikhil")
CLONES = {"nikhil": "nikhils-personal-voice",   # same clone + settings as time-freeze / giant-light
          "mark": "voice_preview_mark---casual-relaxed-and-light"}   # black-hole-hands Mark clone (try SEED=7)
CLONE = VOICE in CLONES
REF = ROOT / "src/assets/voices" / CLONES.get(VOICE, "nikhils-personal-voice")
REPO = "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit" if CLONE else "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit"   # user rule 11-27: clones use the cached 0.6B Base only, never download 1.7B
INSTRUCT = os.environ.get("INSTRUCT", "natural")  # CustomVoice only (user pick 11-22)
SEED, SR = int(os.environ.get("SEED", 172381339)), 24000

text = " ".join(l.strip() for l in (HERE / "script.voice.txt").read_text().splitlines() if l.strip()).rstrip(",")
OUT.mkdir(parents=True, exist_ok=True)
t0 = time.time()
if VOICE.startswith("kokoro:"):
    from kokoro_onnx import Kokoro
    C = Path.home() / ".cache/kokoro-onnx"; REPO, INSTRUCT, SEED = "kokoro-v1.0.onnx", None, None
    v = VOICE.split(":")[1]; k = Kokoro(str(C / "kokoro-v1.0.onnx"), str(C / "voices-v1.0.bin")); load_s = time.time() - t0; t = time.time()
    audio, SR = k.create(text, voice=v, speed=float(os.environ.get("SPEED", 1)), lang="en-gb" if v[0] == "b" else "en-us")
    gen_s = time.time() - t
else:
    import mlx.core as mx
    from mlx_audio.tts.utils import load_model
    model = load_model(REPO)
    load_s = time.time() - t0

    mx.random.seed(SEED); np.random.seed(SEED % 2**32)
    t = time.time()
    if CLONE:
        gen = model.generate(text=text, ref_audio=str(REF.with_suffix(".wav")), ref_text=REF.with_suffix(".txt").read_text().strip(), lang_code="auto",
                             temperature=0.9, top_k=50, top_p=0.9, repetition_penalty=float(os.environ.get("REP", 1.5)), max_tokens=4000)
    else:
        gen = model.generate(text=text, voice=VOICE, instruct=INSTRUCT, lang_code="english",
                             temperature=0.9, top_k=50, top_p=1.0, repetition_penalty=1.05, max_tokens=4000)
    audio = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in gen])
    gen_s = time.time() - t

with wave.open(str(OUT / "voice.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
info = {"repo": REPO, "voice": VOICE, "instruct": None if CLONE else INSTRUCT, "seed": SEED, "text": text,
        "total_s": round(len(audio) / SR, 2), "load_s": round(load_s, 2), "gen_s": round(gen_s, 2),
        "wall_s": round(time.time() - t0, 2)}
(OUT / "timing.json").write_text(json.dumps(info, indent=1))
print(f"voice {info['total_s']} s | model load {info['load_s']} s | generation {info['gen_s']} s | wall {info['wall_s']} s")
