"""Voice for every section: Kokoro (kokoro-onnx 0.6.1) voice "am_puck", models in ~/.cache/kokoro-onnx.
Run: uv run --no-project --with kokoro-onnx --with soundfile python build/voice.py

usage (from the workspace root, playground stopped - 8 GB RAM fits one model):
    .venv/bin/python src/hyperframes/videos/last-real-programmers-puck/build/voice.py [section-id ...]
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

import hashlib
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
SCRIPT = REPO / "input/last-real-programmers/script-puck.txt"  # v3 fork (2026-11-03); script.txt stays the own-voice/Russell source
VOICE = REPO / "src/assets/voices/nikhils-personal-voice"
PARTS = PROJ / "assets/voice/parts"
SEEDS = PARTS / "seeds.json"
MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
P = dict(temperature=0.9, top_k=50, top_p=1.0, repetition_penalty=1.5, max_tokens=2000)
BASE_SEED = 172381338
GROUP = 0  # Kokoro drops words on long multi-sentence inputs: one sentence per take
GAP_S = 0.1
ATEMPO = 1.0  # Russell's natural pace (~19 chars/s) already matches the own-voice cut at 1.1
CLIP_PRE, CLIP_POST = 0.25, 0.35  # silence around a quote clip, in final (post-atempo) seconds
SPEED = 1.12  # 2026-11-03: Kokoro native speed (1.08 = only -3%, 1.12 = -8% duration); 1.0 ran 8:32
CPS = 17.0 * SPEED  # Kokoro am_puck (rough; only drives the babble check)
# spoken forms: the script stays as approved, the TTS hears these
SAY = [
    (r"\bClaude\b", "Clawd"), (r"\bChatGPT\b", "Chat G P T"), (r"\bGPT-4\b", "G P T four"), (r"\bDORA\b", "Doorah"),
    (r"\bGitHub\b", "Git hub"), (r"\bKarpathy\b", "Kar pathy"), (r"\bAndrej\b", "Andrey"),
    (r"\bReplit's\b", "Rep lit's"), (r"\bReplit\b", "Rep lit"), (r"\bSaaStr\b", "SaaS ter"), (r"\bMasad\b", "Ma sad"),
    (r"\bLlama 4\b", "Lama four"), (r"\bStenberg\b", "Sten berg"), (r"\bMETR\b", "meter"), (r"\bTidelift's\b", "Tide lift's"),
    (r"\bA\.I\.(?=\s+[A-Z\"]|\s*$)", "AI."), (r"\bA\.I\.", "AI"), (r"\bCopilot\b", "Co-pilot"), (r"\ba hundred thousand dollars\b", "one hundred thousand dollars"),
    (r"\btwenty percent faster\b", "twenty percent, faster"),  # Phonon misreads
    (r"\bSignalFire\b", "Signal Fire"), (r"\bLeetCode\b", "Leet code"),
]
def gap(audio: np.ndarray, sr: int, db: float = -40) -> float:
    """longest run of silence inside a take, seconds (Phonon sometimes stalls mid-take)"""
    hop = int(sr * 0.01); n = len(audio) // hop
    quiet = 20 * np.log10(np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)) < db
    best = run = 0
    for q in quiet:
        run = run + 1 if q else 0; best = max(best, run)
    return best / 100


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
    text = say(text)
    segs, cur = [], ""
    for s in (x for piece in re.split(r"(\[\[CLIP:[\w-]+\]\])", text) for x in _SENT.split(piece)):
        s = s.strip()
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


_kok = None


def speak(text: str, seed: int) -> tuple[np.ndarray, int]:  # seed unused: Kokoro is deterministic
    global _kok
    if _kok is None:
        from kokoro_onnx import Kokoro
        K = Path.home() / ".cache/kokoro-onnx"
        _kok = Kokoro(str(K / "kokoro-v1.0.onnx"), str(K / "voices-v1.0.bin"))
    audio, sr = _kok.create(text, voice="am_puck", speed=SPEED, lang="en-us")
    return np.asarray(audio, dtype=np.float32), sr


def build(sec: str, text: str, seeds: dict, reroll: set[int]) -> None:
    segs = segments(text)
    parts = []
    for i, seg in enumerate(segs):
        if (c := re.fullmatch(r"\[\[CLIP:([\w-]+)\]\]", seg)):
            parts.append(c.group(1))  # silence, sized in the join below
            continue
        key = f"{sec}-{hashlib.sha1(f'{SPEED}|{seg}'.encode()).hexdigest()[:10]}"
        path = PARTS / f"{key}.wav"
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
                ok = 0.55 * want <= dur <= 1.8 * want and gap(audio, sr) < 0.9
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
            audio.append(np.zeros(int(GAP_S * sr), dtype=np.float32))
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
