"""Voice for armor-bullets: Qwen3-TTS Base clone of src/assets/voices/nikhils-personal-voice.

usage (from the workspace root, playground stopped - 8 GB RAM fits one model):
    .venv/bin/python src/hyperframes/videos/armor-bullets/build/voice.py [section-id ...]
    ... voice.py --reroll s7-eviction:3      # new seed for one segment, then rebuild that section

Same settings as the approved playground Brian take b5879fc43a (temp 0.9, top_p 1, top_k 50,
repetition penalty 1.5, sentence split grouped to 220 chars, 100 ms gap, atempo 1.1 = the leetcode-sorry
"less AI-sounding" settings). A `# CLIP <name> ...` script line leaves a silent hole the length of
assets/clips/<name>.mp4 (+ pads) for the quote clip to play in. Each segment is cached in
assets/voice/parts/<section>-<nn>.wav (seed in parts/seeds.json), so a bad sentence is re-rolled alone.
A take far longer or shorter than the text implies (Qwen sometimes babbles or stops early) is re-rolled
automatically. Output: assets/voice/<section>.wav (48 kHz mono, -16 LUFS).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np
import soundfile as sf

PROJ = Path(__file__).resolve().parents[1]
REPO = PROJ.parents[3]
SCRIPT = REPO / "input/armor-bullets/script.txt"
# The take the user picked out of output/voice-tests/mark-sizes (2026-11-06): 1.7B "take10-like".
# mark-sweep/key.json pins take-10 = ref mark-el-6s (the -19.7 LUFS normalised copy), temp 0.9, top_p 0.9, seed 1234.
VOICE = REPO / "src/assets/voices/mark-el-6s"
PARTS = PROJ / "assets/voice/parts"
SEEDS = PARTS / "seeds.json"
MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
P = dict(temperature=0.9, top_k=50, top_p=0.9, repetition_penalty=1.5, max_tokens=2000)  # take10-like
BASE_SEED = 1234
GROUP = 1  # one sentence per take: fresh intonation, real pauses (ref pacing)
GAP_S = 0.15
GAPS = [1.5, 0.25, 0.8, 1.1, 1.2, 0.45, 1.1, 0.8, 0.35, 0.5]  # seconds of action after each sentence: the SFX beats, sets the film to about 37 s
ATEMPO = 1.0
CLIP_PRE, CLIP_POST = 0.25, 0.35  # silence around a quote clip, in final (post-atempo) seconds
CPS = 17.5  # Brian through Qwen: ~18.5 chars/s on the approved take
# spoken forms: the script stays as approved, the TTS hears these
SAY = [
    (r"\bmace\b", "mayce"), (r"chain mail", "chain male"),
    (r"\bMIT\b", "M.I.T."), (r"\bAI's\b", "A.I.'s"), (r"\bAI\b", "A.I."), (r"\bQwen\b", "Kwenn"),
    (r"Weight-Space", "Weight Space"), (r"Breakout-playing", "Breakout playing"),
    (r"0\.016%", "zero point zero one six percent"), (r"\b8%", "eight percent"), (r"\b48%", "forty eight percent"),
    (r"\b517\b", "five seventeen"), (r"\b500 million\b", "five hundred million"), (r"\b25\b", "twenty five"),
]
_SENT = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+")


def log(msg: str) -> None:
    print(f"[voice {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def sections() -> dict[str, str]:
    out, cur = {}, None
    for line in SCRIPT.read_text().splitlines():
        m = re.match(r"##\s+(\S+)", line)
        if m:
            cur = m.group(1)
            out[cur] = ""
        elif cur and (c := re.match(r"#\s*CLIP\s+(\w[\w-]*)", line)):
            out[cur] = f"{out[cur]} [[CLIP:{c.group(1)}]]".strip()
        elif cur and line.strip() and not line.startswith("#"):
            out[cur] = (out[cur] + " " + line.strip()).strip()
    return out


def say(text: str) -> str:
    for pat, rep in SAY:
        text = re.sub(pat, rep, text)
    return text


def segments(text: str) -> list[str]:
    segs, cur = [], ""
    for s in (x for piece in re.split(r"(\[\[CLIP:[\w-]+\]\])", text) for x in _SENT.split(piece)):
        s = say(s.strip())  # after the split: "M.I.T. research" must not end a sentence
        if not s:
            continue
        if s.startswith("[[CLIP:"):  # a quote clip always stands alone
            segs, cur = segs + ([cur] if cur else []) + [s], ""
            continue
        if cur and len(cur) + 1 + len(s) > GROUP:
            segs.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}" if cur else s
    return segs + [cur] if cur else segs


def trim(audio: np.ndarray, sr: int, db: float = -50) -> np.ndarray:
    hop = int(sr * 0.01)
    n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    loud = np.flatnonzero(20 * np.log10(rms) > db)
    if not len(loud):
        return audio
    a, b = max(0, loud[0] - 3) * hop, min(len(audio), (loud[-1] + 6) * hop)
    return audio[a:b]


_model = None


def model():
    global _model
    if _model is None:
        from mlx_audio.tts.utils import load_model
        t = time.time()
        _model = load_model(MODEL)
        log(f"loaded {MODEL} in {time.time() - t:.1f} s")
    return _model


def speak(text: str, seed: int) -> tuple[np.ndarray, int]:
    import mlx.core as mx
    m = model()
    mx.random.seed(seed)
    np.random.seed(seed % 2**32)
    ref_text = (VOICE.with_suffix(".txt")).read_text().strip()
    gen = m.generate(text=text, ref_audio=str(VOICE.with_suffix(".wav")), ref_text=ref_text, lang_code="auto", **P)
    audio = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in gen])
    return audio, int(getattr(m, "sample_rate", 24000))


def build(sec: str, text: str, seeds: dict, reroll: set[int]) -> None:
    segs = segments(text)
    parts = []
    for i, seg in enumerate(segs):
        if (c := re.fullmatch(r"\[\[CLIP:([\w-]+)\]\]", seg)):
            parts.append(c.group(1))  # silence, sized in the join below
            continue
        path = PARTS / f"{sec}-{i:02d}.wav"
        key = f"{sec}-{i:02d}"
        if i in reroll and path.exists():
            path.unlink()
            seeds[key] = seeds.get(key, BASE_SEED + i) + 1000
        if not path.exists():
            want = len(seg) / CPS
            seed = seeds.get(key, BASE_SEED + i)
            for attempt in range(4):
                t = time.time()
                audio, sr = speak(seg, seed)
                audio = trim(audio, sr)
                dur = len(audio) / sr
                ok = 0.55 * want <= dur <= 1.8 * want
                log(f"{key} try {attempt + 1}: {dur:5.1f} s (want ~{want:4.1f}) in {time.time() - t:5.1f} s "
                    f"{'ok' if ok else 'RE-ROLL'}  {seg[:60]}")
                if ok:
                    break
                seed += 1000
            sf.write(str(path), audio, sr, subtype="FLOAT")
            seeds[key] = seed
            SEEDS.write_text(json.dumps(seeds, indent=1))
        parts.append(path)

    audio, sr = [], None
    sr = next(sf.info(str(p)).samplerate for p in parts if isinstance(p, Path))
    for k, p in enumerate(parts):
        if isinstance(p, str):  # quote clip hole: CLIP_PRE + clip + CLIP_POST after atempo, minus the two joins
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                        str(PROJ / f"assets/clips/{p}.mp4")], capture_output=True, text=True).stdout)
            a = np.zeros(int(((CLIP_PRE + dur + CLIP_POST) * ATEMPO - 2 * GAP_S) * sr), dtype=np.float32)
            log(f"{sec}: hole for clip {p} ({dur:.2f} s)")
        else:
            a, sr = sf.read(str(p), dtype="float32")
        audio.append(a)
        if k < len(parts) - 1:
            audio.append(np.zeros(int(GAPS[k] * sr), dtype=np.float32))
    raw = PROJ / f"assets/voice/{sec}.raw.wav"
    sf.write(str(raw), np.concatenate(audio), sr, subtype="FLOAT")
    out = PROJ / f"assets/voice/{sec}.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af",
                    f"adelay=60,afade=t=in:d=0.005,atempo={ATEMPO},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,areverse,"
                    "afade=t=in:d=0.03,areverse", "-ac", "1", str(out)], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(out)], capture_output=True, text=True).stdout)
    log(f"== {sec}: {len(parts)} segments, {d:.2f} s -> {out.relative_to(PROJ)}")


def main() -> None:
    args = sys.argv[1:]
    reroll: dict[str, set[int]] = {}
    if "--reroll" in args:
        i = args.index("--reroll")
        for spec in args[i + 1:]:
            s, n = spec.split(":")
            reroll.setdefault(s, set()).add(int(n))
        args = args[:i] + list(reroll)
    PARTS.mkdir(parents=True, exist_ok=True)
    seeds = json.loads(SEEDS.read_text()) if SEEDS.exists() else {}
    secs = sections()
    for sec in args or list(secs):
        build(sec, secs[sec], seeds, reroll.get(sec, set()))


if __name__ == "__main__":
    main()
