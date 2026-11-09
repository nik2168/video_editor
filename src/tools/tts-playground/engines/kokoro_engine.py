"""Kokoro (ONNX): 54 preset voices, runs in-process. Weights live in ~/.cache/kokoro-onnx."""
from __future__ import annotations

import time
from pathlib import Path
from typing import Callable

import numpy as np

DIR = Path.home() / ".cache" / "kokoro-onnx"
ONNX, VOICES = DIR / "kokoro-v1.0.onnx", DIR / "voices-v1.0.bin"
SR = 24000
LANGS = {"a": "en-us", "b": "en-gb", "h": "hi", "e": "es", "f": "fr", "i": "it", "p": "pt-br", "j": "ja", "z": "cmn"}
LANG_NAMES = {"a": "American", "b": "British", "h": "Hindi", "e": "Spanish", "f": "French", "i": "Italian",
              "p": "Portuguese", "j": "Japanese", "z": "Chinese"}


def files_bytes() -> int | None:
    try:
        return ONNX.stat().st_size + VOICES.stat().st_size
    except OSError:
        return None


def voice_ids() -> list[str]:
    try:
        return sorted(np.load(VOICES).files)
    except Exception:
        return ["am_puck"]  # weights missing: the model shows as "missing" anyway


def describe(vid: str) -> tuple[str, str, str]:
    """(display name, group, description) for a voice id like am_puck."""
    lang, gender, name = LANG_NAMES.get(vid[0], vid[0]), "female" if vid[1] == "f" else "male", vid[3:].title()
    return f"{name} ({lang} {gender})", f"Kokoro · {lang}", f"{lang} {gender}"


def load():
    from kokoro_onnx import Kokoro

    return Kokoro(str(ONNX), str(VOICES))


def generate(model, segments: list[str], p: dict, on_chunk: Callable[[int, np.ndarray, dict], None],
             on_segment: Callable[[int, str], None], cancelled: Callable[[], bool], cancelled_exc: type[Exception]) -> int:
    voice = p.get("ref") or "am_puck"
    lang = LANGS.get(voice[0], "en-us")
    gap = np.zeros(int(SR * p.get("segment_gap", 0) / 1000), dtype=np.float32)
    for si, seg in enumerate(segments):
        if cancelled():
            raise cancelled_exc()
        on_segment(si, seg)
        t0 = time.time()
        audio, _ = model.create(seg, voice=voice, speed=float(p.get("speed", 1.0)), lang=lang)
        audio = np.asarray(audio, dtype=np.float32)
        took = time.time() - t0
        on_chunk(si, audio, {"proc_s": took, "peak_gb": 0.0, "final": True, "rtf": took / max(len(audio) / SR, 1e-6)})
        if len(gap) and si < len(segments) - 1:
            on_chunk(si, gap, {"silence": True})
    return SR
