"""Clone a voice with Chatterbox Multilingual or Qwen3-TTS Base and speak some text.

    make clone VOICE=elevenlabs MODEL=chatterbox TEXT="Hello there."
    make clone VOICE=~/Downloads/someone.mp4 MODEL=qwen TEXT_FILE=input/x/script.txt
    uv run src/tools/voice/clone.py ~/Downloads/someone.mp4 --qwen --text "Hello there."

VOICE is a name from src/assets/voices/ (nikhils-personal-voice, nikhil_hindi_personal_voice) or any audio/video file. A file becomes a
library voice first: 24 kHz mono, leading silence trimmed, cut to <= 15 s at a
pause, transcribed (whisper via `npx hyperframes transcribe`) and saved as
src/assets/voices/<name>.wav + .txt + .json, so the playground can use it too.

Takes land in output/voice-tests/<voice>-<model>-<time>.wav.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # every model is already cached; the network here is slow

REPO = Path(__file__).resolve().parents[3]
VOICES = REPO / "src" / "assets" / "voices"
OUT = REPO / "output" / "voice-tests"
SR = 24000
MAX_REF_S = 15.0  # Chatterbox reads only the first 15 s; Qwen ICL degrades with long prefills
MIN_REF_S = 5.0  # Chatterbox refuses anything shorter

MODELS = {
    "chatterbox": "mlx-community/chatterbox-fp16",  # Multilingual: 23 languages incl. Hindi
    "qwen": "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit",
}
DEFAULT_TEMP = {"chatterbox": 0.8, "qwen": 0.9}
# Kept in step with tts-playground/schema.py and the explainatory-motion voice template.
# repetition_penalty under 1.5 is unreachable when cloning: mlx-audio floors the ICL path at
# max(repetition_penalty, 1.5) to stop code degeneration on reference prefills. And measuring
# 19 takes (2026-11-06) found no sampling setting that makes a clone more expressive: seed
# variance swamps both temperature and top_p. The reference clip and the engine are the levers.
QWEN_P = dict(top_k=50, top_p=1.0, repetition_penalty=1.5, max_tokens=2000)
DEFAULT_TEXT = (
    "Claude Code just got mods. A mod is a tiny TypeScript file that hooks into Claude Code, "
    "a bit like a browser extension."
)


def log(msg: str) -> None:
    print(f"[clone] {msg}", file=sys.stderr, flush=True)


def ffmpeg(*args: str) -> str:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed:\n{proc.stderr[-1500:]}")
    return proc.stderr


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    ).stdout.strip()
    return float(out or 0)


def safe_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-.")[:60] or "voice"


# --- turning any file into a library voice ------------------------------------------


def pick_cut(wav: Path) -> float:
    """End point for the reference: the latest near-quietest moment between 8 s and MAX_REF_S.

    Uses the energy minimum rather than true silence, so a clip with music under
    the voice still gets cut between words instead of mid-word.
    """
    import numpy as np
    import soundfile as sf

    audio, sr = sf.read(str(wav), dtype="float32")
    if len(audio) / sr <= MAX_REF_S:
        return len(audio) / sr
    hop = int(sr * 0.02)
    frames = len(audio) // hop
    rms = np.sqrt(np.mean(audio[: frames * hop].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    smooth = np.convolve(rms, np.ones(10) / 10, mode="same")  # 200 ms window
    lo, hi = int((MIN_REF_S + 3) / 0.02), int(MAX_REF_S / 0.02)
    window = smooth[lo:hi]
    quiet = np.flatnonzero(window <= window.min() * 2)  # every dip about as quiet as the quietest
    return (lo + int(quiet[-1])) * 0.02  # the latest one: a longer reference clones better


def transcribe(wav: Path) -> str:
    """Whisper (whisper-cpp through the HyperFrames CLI). It writes transcript.json beside the input."""
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "ref.wav"
        shutil.copy(wav, src)
        proc = subprocess.run(["npx", "--yes", "hyperframes", "transcribe", str(src)], capture_output=True, text=True, cwd=REPO)
        out = Path(tmp) / "transcript.json"
        if not out.is_file():
            log(f"transcription failed, Qwen will clone from the speaker embedding only:\n{proc.stderr[-800:]}")
            return ""
        data = json.loads(out.read_text())
    words = data if isinstance(data, list) else data.get("words") or data.get("segments") or []
    text = " ".join((w.get("text") or w.get("word") or "").strip() for w in words)
    return re.sub(r"\s+([,.!?;:])", r"\1", re.sub(r"\s+", " ", text)).strip()


def add_voice(src: Path, name: str, ref_text: str | None = None) -> str:
    VOICES.mkdir(parents=True, exist_ok=True)
    wav, txt, meta = VOICES / f"{name}.wav", VOICES / f"{name}.txt", VOICES / f"{name}.json"
    stamp = {"source_file": str(src.resolve()), "source_mtime": src.stat().st_mtime}
    old = json.loads(meta.read_text()) if meta.is_file() else {}
    if wav.is_file() and all(old.get(k) == v for k, v in stamp.items()):
        log(f"voice '{name}' already prepared from this file")
        return name

    log(f"preparing voice '{name}' from {src}")
    with tempfile.TemporaryDirectory() as tmp:
        full = Path(tmp) / "full.wav"
        ffmpeg("-i", str(src), "-vn", "-ac", "1", "-ar", str(SR),
               "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05", str(full))
        if duration(full) < MIN_REF_S:
            raise SystemExit(f"{src} has under {MIN_REF_S:.0f} s of speech; cloning needs 5-15 s of one speaker.")
        cut = pick_cut(full)
        # no loudness stage here on purpose: normalising this clip to -20 LUFS measured
        # 0.946 speaker similarity against 0.950 for the raw clip over 5 seeds, i.e. no
        # gain and a slight loss, and the limiter is a nonlinear edit the encoder sees
        ffmpeg("-i", str(full), "-t", f"{cut:.3f}",
               "-af", f"afade=t=in:d=0.01,afade=t=out:st={max(0, cut - 0.03):.3f}:d=0.03", str(wav))
    log(f"reference: {duration(wav):.1f} s -> {wav.relative_to(REPO)}")
    text = ref_text.strip() if ref_text else transcribe(wav)
    txt.write_text(text + "\n" if text else "")
    log(f"transcript: {text or '(none)'}")
    meta.write_text(json.dumps(old | stamp, indent=2) + "\n")
    return name


def resolve_voice(arg: str, name: str | None, ref_text: str | None = None) -> str:
    path = Path(arg).expanduser()
    if path.is_file():
        return add_voice(path, safe_name(name or path.stem), ref_text)
    if (VOICES / f"{arg}.wav").is_file():
        return arg
    known = ", ".join(sorted(p.stem for p in VOICES.glob("*.wav"))) or "none yet"
    raise SystemExit(f"'{arg}' is neither a file nor a voice in src/assets/voices/ (have: {known}).")


# --- synthesis ------------------------------------------------------------------------


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def synth(model_key: str, voice: str, text: str, temp: float, gap_s: float, seed: int | None):
    import mlx.core as mx
    import numpy as np
    from mlx_audio.tts.utils import load_model

    if seed is not None:
        mx.random.seed(seed)
        np.random.seed(seed)
    ref = str(VOICES / f"{voice}.wav")
    ref_text = (VOICES / f"{voice}.txt").read_text().strip() if (VOICES / f"{voice}.txt").is_file() else ""

    t0 = time.time()
    model = load_model(MODELS[model_key])
    log(f"loaded {MODELS[model_key]} in {time.time() - t0:.1f} s")
    sr = int(getattr(model, "sample_rate", SR))
    meta = VOICES / f"{voice}.json"
    lang = "hi" if meta.is_file() and json.loads(meta.read_text()).get("lang") == "hi" else "en"
    if model_key == "chatterbox":
        conds = model.prepare_conditionals(ref, SR, 0.5)  # 0.5 = neutral exaggeration
    elif not ref_text:
        log("no transcript for this voice: Qwen clones from the speaker embedding only (less exact)")

    gap = np.zeros(int(gap_s * sr), dtype=np.float32)
    parts = []
    for i, sent in enumerate(sentences(text)):
        if model_key == "chatterbox":
            gen = model.generate(text=sent, conds=conds, lang_code=lang, temperature=temp)
        else:
            gen = model.generate(text=sent, ref_audio=ref, ref_text=ref_text or None, lang_code="auto",
                                 temperature=temp, **QWEN_P)
        audio = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in gen])
        parts.append(audio)
        log(f"  {i + 1}: {len(audio) / sr:4.1f} s  {sent[:70]}")
    joined = [x for part in parts for x in (part, gap)][:-1]
    return np.concatenate(joined), sr


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voice", help="voice name in src/assets/voices/ or an audio/video file to clone")
    ap.add_argument("--model", choices=sorted(MODELS), default="chatterbox")
    ap.add_argument("--qwen", dest="model", action="store_const", const="qwen", help="same as --model qwen")
    ap.add_argument("--chatterbox", dest="model", action="store_const", const="chatterbox", help="same as --model chatterbox")
    ap.add_argument("--text", help="text to speak")
    ap.add_argument("--text-file", type=Path, help="file with the text to speak")
    ap.add_argument("--temp", type=float, help="sampling temperature (default: the voice's saved value)")
    ap.add_argument("--gap", type=float, default=0.3, help="silence between sentences, seconds")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--name", help="library name when VOICE is a file (default: file name)")
    ap.add_argument("--ref-text", help="exact transcript of the reference clip; skips whisper (use when you know it)")
    ap.add_argument("--out", type=Path, help="output wav (default: output/voice-tests/...)")
    ap.add_argument("--play", action="store_true", help="play the take with afplay")
    a = ap.parse_args()

    if a.text_file:
        text = a.text_file.expanduser().read_text()
    else:
        text = a.text or DEFAULT_TEXT
    voice = resolve_voice(a.voice, a.name, a.ref_text)
    meta_path = VOICES / f"{voice}.json"
    meta = json.loads(meta_path.read_text()) if meta_path.is_file() else {}
    temp = a.temp if a.temp is not None else meta.get(a.model, {}).get("temperature", DEFAULT_TEMP[a.model])

    log(f"voice={voice} model={a.model} temp={temp}")
    t0 = time.time()
    audio, sr = synth(a.model, voice, text, temp, a.gap, a.seed)

    import soundfile as sf

    out = a.out or OUT / f"{voice}-{a.model}-{time.strftime('%Y%m%d-%H%M%S')}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, audio, sr)
    log(f"done in {time.time() - t0:.1f} s: {len(audio) / sr:.1f} s of audio")
    print(out)
    if a.play:
        subprocess.run(["afplay", str(out)])


if __name__ == "__main__":
    main()
