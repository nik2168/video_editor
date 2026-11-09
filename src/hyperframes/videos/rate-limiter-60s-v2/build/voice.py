"""Voice for every section: Kokoro v1.0 (onnx) voice "am_puck" (the Puck cut; the Russell cut lives in ../google-geothermal-long).
v2 (2026-11-03): script-puck.md, one Kokoro call per sentence (fresh intonation each time), pauses set by punctuation,
and a [beat] marker in the script for a longer pause before reveals and at topic turns.

    uv run --no-project --with kokoro-onnx --with soundfile python src/hyperframes/videos/google-geothermal-long-puck/build/voice.py [section-id ...]

Kokoro is deterministic, so each sentence is cached by a hash of (voice, speed, text) in assets/voice/parts2/: editing one
sentence re-voices only that sentence. Model + voices: ~/.cache/kokoro-onnx/. Output: assets/voice/<section>.wav (48 kHz mono).
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

PROJ = Path(__file__).resolve().parents[1]
REPO = PROJ.parents[3]
SCRIPT = REPO / "input/rate-limiter-60s/script.md"
KOKORO = Path.home() / ".cache/kokoro-onnx"
VOICE = "am_puck"
SPEED = float(os.environ.get("PUCK_SPEED", "1.06"))  # global pace (A/B 2026-11-03)
SPEEDS = {}
PARTS = PROJ / "assets/voice/parts2"
GAP = {".": 0.24, "?": 0.42, "!": 0.3}  # pause after a sentence, by its last mark
BEAT = 0.6  # pause for a [beat] marker
CLIP_PRE, CLIP_POST = 0.25, 0.35  # silence around a quote clip
# spoken forms: the script stays readable, the TTS hears these
SAY = [  # names stay raw: Kokoro's phonemizer gets Fervo, Pichai, Larderello, Basel, Pohang, Piero Ginori Conti right;
    # spaced respellings ("Fur voh", "Pi chai") stress every syllable and sound choppy (checked with Tokenizer().phonemize, 2026-11-03)
    (r"\bA\.I\.", "A I"), (r"\bAI\b", "A I"),
    (r"\b429\b", "four twenty nine"), (r"\bSDKs\b", "S D Ks"), (r"\bRedis\b", "Reddiss"), # raw Redis = "ridiz"; raw AWS, API, APIs are right in this script ("A.W.S." was slow, with a pause after it)
]
_SENT = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+")
_MARK = re.compile(r"(\[\[CLIP:[\w-]+\]\]|\[beat\])")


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


def plan(text: str) -> list[tuple[str, str]]:
    """-> [("say", sentence) | ("gap", seconds) | ("clip", name)] in order."""
    out: list[tuple[str, str]] = []
    for piece in _MARK.split(text):
        piece = piece.strip()
        if not piece:
            continue
        if piece == "[beat]":
            if out and out[-1][0] == "gap":
                out[-1] = ("gap", str(BEAT))  # a beat replaces the sentence gap
            else:
                out.append(("gap", str(BEAT)))
        elif c := re.fullmatch(r"\[\[CLIP:([\w-]+)\]\]", piece):
            if out and out[-1][0] == "gap" and float(out[-1][1]) < BEAT:
                out.pop()  # the clip hole brings its own silence
            out.append(("clip", c.group(1)))
        else:
            for s in _SENT.split(piece):
                if s := s.strip():
                    out += [("say", say(s)), ("gap", str(GAP.get(s.rstrip("\"'”’)]")[-1:], 0.24)))]
    while out and out[-1][0] == "gap":
        out.pop()
    return out


def trim(audio: np.ndarray, sr: int, db: float = -50) -> np.ndarray:
    hop = int(sr * 0.01)
    n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    loud = np.flatnonzero(20 * np.log10(rms) > db)
    if not len(loud):
        return audio
    a, b = max(0, loud[0] - 3) * hop, min(len(audio), (loud[-1] + 6) * hop)
    return audio[a:b]


_k = None


def speak(text: str, speed: float) -> tuple[np.ndarray, int]:
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(str(KOKORO / "kokoro-v1.0.onnx"), str(KOKORO / "voices-v1.0.bin"))
    audio, sr = _k.create(text, voice=VOICE, speed=speed, lang="en-us")
    return trim(np.asarray(audio, dtype=np.float32).reshape(-1), int(sr)), int(sr)


def sentence(text: str, speed: float) -> Path:
    path = PARTS / (hashlib.sha1(f"{VOICE}|{speed:.3f}|{text}".encode()).hexdigest()[:12] + ".wav")
    if not path.exists():
        t = time.time()
        audio, sr = speak(text, speed)
        sf.write(str(path), audio, sr, subtype="FLOAT")
        log(f"  {len(audio) / sr:5.1f} s in {time.time() - t:4.1f} s  {text[:70]}")
    return path


def clip_len(name: str) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(PROJ / f"assets/clips/{name}.mp4")], capture_output=True, text=True).stdout)


def build(sec: str, text: str, speed: float | None = None, out: Path | None = None) -> Path:
    speed = speed or SPEED * SPEEDS.get(sec, 1.0)
    out = out or PROJ / f"assets/voice/{sec}.wav"
    PARTS.mkdir(parents=True, exist_ok=True)
    audio, sr = [], 24000
    for kind, val in plan(text):
        if kind == "say":
            a, sr = sf.read(str(sentence(val, speed)), dtype="float32")
            audio.append(a)
        elif kind == "gap":
            audio.append(np.zeros(int(float(val) * sr), np.float32))
        else:
            audio.append(np.zeros(int((CLIP_PRE + clip_len(val) + CLIP_POST) * sr), np.float32))
            log(f"{sec}: hole for clip {val}")
    raw = out.with_suffix(".raw.wav")
    sf.write(str(raw), np.concatenate(audio), sr, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af",
                    "adelay=60,afade=t=in:d=0.005,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,areverse,"
                    "afade=t=in:d=0.03,areverse", "-ac", "1", str(out)], check=True)
    log(f"== {sec}: {sf.info(str(out)).duration:.2f} s at speed {speed:.3f} -> {out.name}")
    return out


def main() -> None:
    secs = sections()
    for sec in sys.argv[1:] or list(secs):
        build(sec, secs[sec])


if __name__ == "__main__":
    main()
