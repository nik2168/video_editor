"""Post-processing: trim, pad, fades, peak or loudness normalization, export.

Trim, pad, fades and peak gain run in numpy. Loudness uses ffmpeg's loudnorm in
two passes (measure, then apply linearly), which lands within about 0.5 LU.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


def _db(x: float) -> float:
    return round(20 * np.log10(max(x, 1e-9)), 2)


def _trim(audio: np.ndarray, sr: int, threshold_db: float) -> tuple[np.ndarray, int, int]:
    frame = max(1, int(sr * 0.01))
    usable = len(audio) // frame * frame
    if usable == 0:
        return audio, 0, 0
    rms = np.sqrt((audio[:usable].reshape(-1, frame) ** 2).mean(1))
    loud = np.nonzero(rms > 10 ** (threshold_db / 20))[0]
    if len(loud) == 0:
        return audio, 0, 0
    start = max(0, loud[0] * frame - frame)
    end = min(len(audio), (loud[-1] + 2) * frame)
    return audio[start:end], start, len(audio) - end


def _ffmpeg(args: list[str]) -> str:
    proc = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", *args], capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip()[-800:] or "ffmpeg failed")
    return proc.stderr


def _loudnorm_json(stderr: str) -> dict:
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.S)
    if not m:
        raise RuntimeError("Could not read the loudness measurement from ffmpeg")
    return json.loads(m.group(0))


def measure_lufs(path: Path) -> float | None:
    try:
        err = _ffmpeg(["-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"])
        return float(_loudnorm_json(err)["input_i"])
    except Exception:
        return None


def process(src: Path, dest_stem: Path, opts: dict) -> dict:
    """Apply the chain to the raw take at `src`; write `dest_stem`.<format>."""
    audio, sr = sf.read(str(src), dtype="float32", always_2d=False)
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    info: dict = {"steps": []}
    # The master switch gates every step that changes the sound; export always runs.
    # Records saved before the switch existed always had clean-up on.
    clean = bool(opts.get("enabled", True))
    info["clean"] = clean

    if clean and opts.get("trim"):
        audio, head, tail = _trim(audio, sr, float(opts.get("trim_db", -50)))
        info["trimmed_ms"] = [round(head / sr * 1000), round(tail / sr * 1000)]
        info["steps"].append("trim")
    fi = min(len(audio), int(sr * float(opts.get("fade_in_ms", 0)) / 1000)) if clean else 0
    fo = min(len(audio), int(sr * float(opts.get("fade_out_ms", 0)) / 1000)) if clean else 0
    if fi:
        audio[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
        info["steps"].append("fade-in")
    if fo:
        audio[len(audio) - fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
        info["steps"].append("fade-out")
    pad = int(sr * float(opts.get("pad_ms", 0)) / 1000) if clean else 0
    if pad:
        audio = np.concatenate([np.zeros(pad, np.float32), audio, np.zeros(pad, np.float32)])
        info["steps"].append("pad")

    norm = opts.get("normalize", "none") if clean else "none"
    peak_db = float(opts.get("peak_db", -1))
    if norm == "peak":
        peak = float(np.max(np.abs(audio))) if len(audio) else 0
        if peak > 0:
            audio = audio * (10 ** (peak_db / 20) / peak)
        info["steps"].append("peak")

    fmt = opts.get("format", "wav")
    out_sr = int(opts.get("sample_rate", sr))
    dest = dest_stem.with_suffix("." + fmt)
    tmp = dest_stem.with_name(dest_stem.name + ".stage.wav")
    sf.write(str(tmp), audio, sr, subtype="FLOAT")
    try:
        filters: list[str] = []
        if norm == "lufs":
            # Integrated loudness shifts exactly with linear gain, so measure once
            # and apply the difference; a limiter only steps in if the gain would
            # push peaks past the ceiling
            target = float(opts.get("lufs", -16))
            measured = measure_lufs(tmp)
            if measured is None or not np.isfinite(measured):
                raise RuntimeError("Could not measure loudness (is the take silent?)")
            audio = audio * (10 ** ((target - measured) / 20))
            ceiling = 10 ** (peak_db / 20)
            if float(np.max(np.abs(audio))) > ceiling:
                filters.append(f"alimiter=limit={ceiling:.4f}:attack=2:release=50:level=false")
            sf.write(str(tmp), audio, sr, subtype="FLOAT")
            info["input_lufs"] = measured
            info["steps"].append(f"loudness {target:g}")
        needs_ffmpeg = filters or fmt != "wav" or out_sr != sr
        if needs_ffmpeg:
            codec = {"wav": ["-c:a", "pcm_s16le"], "flac": ["-c:a", "flac"],
                     "mp3": ["-c:a", "libmp3lame", "-b:a", "192k"]}[fmt]
            args = ["-y", "-i", str(tmp)]
            if filters:
                args += ["-af", ",".join(filters)]
            _ffmpeg(args + ["-ar", str(out_sr), "-ac", "1", *codec, str(dest)])
        else:
            sf.write(str(dest), np.clip(audio, -1, 1), sr, subtype="PCM_16")
    finally:
        tmp.unlink(missing_ok=True)

    final, fsr = sf.read(str(dest), dtype="float32", always_2d=False) if fmt != "mp3" else (audio, sr)
    info.update({
        "file": dest.name,
        "format": fmt,
        "sample_rate": out_sr,
        "duration": round(len(final) / fsr, 3),
        "peak_db": _db(float(np.max(np.abs(final))) if len(final) else 0),
        "rms_db": _db(float(np.sqrt(np.mean(final ** 2))) if len(final) else 0),
        "bytes": dest.stat().st_size,
    })
    if norm == "lufs" or opts.get("measure") or not clean:
        info["lufs"] = measure_lufs(dest)
    return info
