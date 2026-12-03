"""Voice for cat-righting. Narrator = Qwen3-TTS Base clone of mark-el-6s (same settings as gun-fire-sky); girl = Kokoro presets.
usage (workspace root, ONE model at a time):
    .venv/bin/python src/hyperframes/videos/cat-righting/build/voice.py            # missing narrator takes (n1..n11)
    ... voice.py --reroll n3 n7                                                  # new seed for those takes
    ... voice.py --girl                                                          # Kokoro af_heart/af_bella/af_nicole -> output/giant-light/voice-samples
Takes cached in assets/voice/parts/<id>.wav (seeds in parts/seeds.json). Length far off the text -> auto re-roll.
Assembly + Whisper check: build/timing.py."""
from __future__ import annotations
import json, os, re, subprocess, sys, time
from pathlib import Path
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import soundfile as sf

PROJ = Path(__file__).resolve().parents[1]
REPO = PROJ.parents[3]
SCRIPT = REPO / "input/giant-light/script.txt"
VOICE = REPO / "src/assets/voices/voice_preview_mark---casual-relaxed-and-light"
PARTS = PROJ / "assets/voice/parts"
SEEDS = PARTS / "seeds.json"
SAMPLES = REPO / "output/giant-light/voice-samples"
MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
P = dict(temperature=0.9, top_k=50, top_p=0.9, repetition_penalty=1.5, max_tokens=2000)
BASE_SEED = 1234
CPS = 15.0  # calm storyteller pace
KOKORO = Path.home() / ".cache/kokoro-onnx"
PRESETS = ["af_heart", "af_bella", "af_nicole"]
# girl: (text fed to Kokoro, speed, extra gain dB, reverb?)
GIRL = {"g1": ("Hey... are you okay?", 0.95, 0, True), "g2": ("What?", 0.9, -4, True),
        "g3": ("Hello?", 0.95, 0, True), "g4": ("Okay... you're fine. Just drive.", 0.95, 0, False)}
SAY = []


def log(m): print(f"[voice {time.strftime('%H:%M:%S')}] {m}", flush=True)


def lines() -> dict[str, str]:
    """Spoken lines of input/giant-light/script.txt in order -> n1..nN (comments and ## markers skipped)."""
    ls = [l.strip() for l in SCRIPT.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return {f"n{k+1}": l for k, l in enumerate(ls)}


def spoken(t: str) -> str:
    t = t.replace("…", ",").replace("...", ",")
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


def ff(args): subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def girl():
    from kokoro_onnx import Kokoro
    k = Kokoro(str(KOKORO / "kokoro-v1.0.onnx"), str(KOKORO / "voices-v1.0.bin"))
    have = set(k.get_voices()); log(f"voices present: { {p: p in have for p in PRESETS} }")
    SAMPLES.mkdir(parents=True, exist_ok=True)
    for pre in PRESETS:
        outs = []
        for id_, (text, sp, gain, rev) in GIRL.items():
            a, sr = k.create(text, voice=pre, speed=sp, lang="en-us")
            raw = SAMPLES / f".{pre}-{id_}.raw.wav"; sf.write(str(raw), trim(a.astype(np.float32), sr), sr)
            # outdoor: light room echo; car: dry, a bit closer (low shelf warmth); both low-passed gently
            fx = ("aecho=0.85:0.3:45|90:0.18|0.10," if rev else "equalizer=f=200:t=h:w=200:g=2,") + "lowpass=f=7500"
            fx += f",volume={gain}dB,loudnorm=I=-18:TP=-1.5:LRA=7"
            # pad tail so reverb is not cut, then re-trim
            ff(["-i", str(raw), "-af", "apad=pad_dur=0.5," + fx + ",aresample=48000", "-ac", "1", str(SAMPLES / f"{pre}-{id_}.wav")])
            raw.unlink(); outs.append(SAMPLES / f"{pre}-{id_}.wav")
        sil = SAMPLES / ".sil.wav"; ff(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.7", str(sil)])
        lst = SAMPLES / ".list.txt"
        lst.write_text("".join(f"file '{p}'\nfile '{sil}'\n" for p in outs))
        ff(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(SAMPLES / f"{pre}-all.wav")])
        sil.unlink(); lst.unlink(); log(f"{pre} done")


GIRLQ_REF = REPO / "src/assets/voices/girl-anxious-klett"
GIRLQ_TEXT = {"g1": "Hey... are you okay?", "g2": "What?", "g3": "Hello?", "g4": "Okay... you're fine. Just drive."}
GIRLQ_SEEDS = [5001, 5002, 5003]  # extra seeds via: --girlq g2:5004


def girlq(extra):
    """Qwen clone of the Klett ref: parts/q-<id>-<seed>.wav, trimmed at -42 dB (breath tails). Whisper-check in timing.py --qcheck."""
    import mlx.core as mx
    from mlx_audio.tts.utils import load_model
    PARTS.mkdir(parents=True, exist_ok=True)
    m = None; ref_text = GIRLQ_REF.with_suffix(".txt").read_text().strip()
    jobs = [(i, s) for i in GIRLQ_TEXT for s in GIRLQ_SEEDS] + [(e.split(":")[0], int(e.split(":")[1])) for e in extra]
    for id_, seed in jobs:
        path = PARTS / f"q-{id_}-{seed}.wav"
        if path.exists(): continue
        m = m or load_model(MODEL)
        mx.random.seed(seed); np.random.seed(seed % 2**32); t0 = time.time()
        gen = m.generate(text=GIRLQ_TEXT[id_], ref_audio=str(GIRLQ_REF.with_suffix(".wav")), ref_text=ref_text, lang_code="auto", **P)
        a = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in gen]); sr = int(getattr(m, "sample_rate", 24000))
        raw = len(a) / sr; a = trim(a, sr, -42)
        sf.write(str(path), a, sr, subtype="FLOAT"); log(f"q-{id_}-{seed}: {len(a)/sr:.2f}s (raw {raw:.2f}) {time.time()-t0:.0f}s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--girlq" in a: girlq(a[a.index("--girlq") + 1:]); sys.exit()
    if "--girl" in a: girl()
    else: narrator(set(a[1:]) if a[:1] == ["--reroll"] else set())
