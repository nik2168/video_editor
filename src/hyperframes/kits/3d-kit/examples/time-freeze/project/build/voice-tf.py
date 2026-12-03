"""Voice for time-freeze (narrator only; copy of build/voice-long.py). Qwen3-TTS Base clone of mark-el-6s, same settings as giant-light/gun-fire-sky.
usage (workspace root, ONE model at a time):
    .venv/bin/python src/hyperframes/videos/time-freeze/build/voice-tf.py            # missing takes (n1..n10)
    ... voice-tf.py --reroll n3 n7                                                   # new seed for those takes
Takes cached in assets/voice/parts/<id>.wav (seeds in parts/seeds.json). Length far off the text -> auto re-roll.
Assembly + Whisper check: build/timing-tf.py."""
from __future__ import annotations
import json, os, re, subprocess, sys, time
from pathlib import Path
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import soundfile as sf

PROJ = Path(__file__).resolve().parents[1]
REPO = PROJ.parents[3]
SCRIPT = REPO / "input/time-freeze/script.voice.txt"
VOICE = REPO / "src/assets/voices/voice_preview_mark---casual-relaxed-and-light"
PARTS = PROJ / "assets/voice/parts"
SEEDS = PARTS / "seeds.json"
SAMPLES = REPO / "output/time-freeze/voice-samples"
MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
P = dict(temperature=0.9, top_k=50, top_p=0.9, repetition_penalty=1.5, max_tokens=2000)
BASE_SEED = 1234
CPS = 15.0  # calm storyteller pace
SAY = []


def log(m): print(f"[voice {time.strftime('%H:%M:%S')}] {m}", flush=True)


def lines() -> dict[str, str]:
    """Spoken lines of input/giant-light/script.txt in order -> n1..nN (comments and ## markers skipped)."""
    ls = [l.strip() for l in SCRIPT.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return {f"n{k+1}": l for k, l in enumerate(ls)}


def spoken(t: str) -> str:
    t = t.replace("…", ",").replace("...", ",").lstrip(" ,")
    for p, r in SAY: t = re.sub(p, r, t)
    return t


def trim(a, sr, db=-50):
    hop = int(sr * .01); n = len(a) // hop
    rms = np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    loud = np.flatnonzero(20 * np.log10(rms) > db)
    return a if not len(loud) else a[max(0, loud[0] - 3) * hop:min(len(a), (loud[-1] + 6) * hop)]


def narrator(reroll: set[str]):
    import mlx.core as mx
    from mlx_audio.tts.utils import load_model
    PARTS.mkdir(parents=True, exist_ok=True)
    seeds = json.loads(SEEDS.read_text()) if SEEDS.exists() else {}
    m = None
    ref_text = VOICE.with_suffix(".txt").read_text().strip()
    for k, (id_, text) in enumerate((i, t) for i, t in lines().items() if i[0] == "n"):
        path = PARTS / f"{id_}.wav"
        if id_ in reroll and path.exists():
            path.unlink(); seeds[id_] = seeds.get(id_, BASE_SEED + k) + 1000
        if path.exists(): continue
        m = m or load_model(MODEL)
        seg = spoken(text); want = len(seg) / CPS; seed = seeds.get(id_, BASE_SEED + k)
        for attempt in range(4):
            mx.random.seed(seed); np.random.seed(seed % 2**32); t0 = time.time()
            gen = m.generate(text=seg, ref_audio=str(VOICE.with_suffix(".wav")), ref_text=ref_text, lang_code="auto", **P)
            a = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in gen])
            a = trim(a, int(getattr(m, "sample_rate", 24000))); d = len(a) / int(getattr(m, "sample_rate", 24000))
            ok = 0.6 * want <= d <= 1.6 * want
            log(f"{id_} try {attempt+1} seed {seed}: {d:.1f}s (want ~{want:.1f}) {time.time()-t0:.0f}s {'ok' if ok else 'RE-ROLL'}")
            if ok: break
            seed += 1000
        sf.write(str(path), a, int(getattr(m, "sample_rate", 24000)), subtype="FLOAT")
        seeds[id_] = seed; SEEDS.write_text(json.dumps(seeds, indent=1))



if __name__ == "__main__":
    a = sys.argv[1:]
    narrator(set(a[1:]) if a[:1] == ["--reroll"] else set())
