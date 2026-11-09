"""Voice for every section: phonon 40m-en preset voice "Russell" (local ollama TTS, user's pick 2026-11-02).

usage (from the workspace root, ollama serving phonon on localhost:11434):
    .venv/bin/python src/hyperframes/videos/google-geothermal-long/build/voice.py [section-id ...]
    ... voice.py --reroll s7-efficiency:3      # regenerate one segment, then rebuild that section

The script (input/google-geothermal-long/script.md, "## <section-id>" headings) is split into sentence groups of
<= GROUP chars; each group is cached in assets/voice/parts/<section>-<nn>.wav, so a bad sentence is redone alone.
A take far longer or shorter than the text implies is retried automatically. Never denoise phonon output (clean TTS
gets clicks from DeepFilterNet); build/pro.py runs pro_voice.py --no-denoise. Output: assets/voice/<section>.wav (48 kHz mono).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import urllib.request

import numpy as np
import soundfile as sf

PROJ = Path(__file__).resolve().parents[1]
REPO = PROJ.parents[3]
SCRIPT = REPO / "input/google-geothermal-long/script.md"
API, TTS_MODEL, VOICE = "http://localhost:11434/v1/audio/speech", "phonon:40m-en", "Russell"
PARTS = PROJ / "assets/voice/parts"
SEEDS = PARTS / "seeds.json"
BASE_SEED = 172381338
GROUP = 220
GAP_S = 0.16
ATEMPO = 1.0
CLIP_PRE, CLIP_POST = 0.25, 0.35  # silence around a quote clip, in final (post-atempo) seconds
CPS = 19.5  # Russell on phonon 40m-en: 408 chars in 20.5 s on the 2026-11-02 test line
# spoken forms: the script stays as approved, the TTS hears these
SAY = [
    (r"\bFervo\b", "Fur voh"), (r"\bPichai\b", "Pi chai"), (r"\bLarderello\b", "Lar deh rello"), (r"\bOlkaria\b", "Ol karia"),
    (r"\bPohang\b", "Poe hang"), (r"\bisobutane\b", "eye so byou tane"), (r"\bA\.I\.", "A I"), (r"\bAI\b", "A I"),
    (r"\bTWh\b", "terawatt hours"), (r"\bGW\b", "gigawatts"), (r"\bMW\b", "megawatts"), (r"°C", " degrees Celsius"),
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


def speak(text: str, seed: int) -> tuple[np.ndarray, int]:
    body = json.dumps({"model": TTS_MODEL, "voice": VOICE, "input": text, "response_format": "wav", "seed": seed}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    tmp = PARTS / ".tmp.wav"
    tmp.write_bytes(urllib.request.urlopen(req, timeout=600).read())
    audio, sr = sf.read(str(tmp), dtype="float32")
    return (audio if audio.ndim == 1 else audio.mean(1)), sr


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
