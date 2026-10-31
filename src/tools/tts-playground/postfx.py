"""Post-processing: repair, clean-up, level, export.

Every take is processed from its raw file, in this order:
  repair    denoise (DeepFilterNet) and/or pro voice (src/tools/voice/pro_voice.py: EQ measured on
            this voice, compressor, de-ess). Both run as subprocesses and are cached next
            to the take, so a later change to clean-up or level never re-runs them
  clean-up  trim, fades and padding (numpy)
  level     peak gain, or loudness to a LUFS target: "whole take" is one linear
            gain, "even out" first evens quiet and loud parts with dynaudnorm.
            Loudness is measured with ffmpeg's loudnorm and lands within ~0.5 LU.
  export    format and sample rate
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

import numpy as np
import soundfile as sf

import sysmon

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
TOOLS = Path(__file__).resolve().parents[1]
DEEP_FILTER = TOOLS / "deep-filter"
PRO_VOICE = TOOLS / "voice" / "pro_voice.py"
EVEN_OUT = "dynaudnorm=f=250:g=15:p=0.9:m=6:t=0.002"

Progress = Callable[[str, float], None]  # (step, seconds into that step)


class Cancelled(Exception):
    pass


def _db(x: float) -> float:
    return round(20 * np.log10(max(x, 1e-9)), 2)


def resolve(opts: dict | None, saved: bool = True) -> dict:
    """Map options saved before the repair and level steps existed onto today's keys.

    `saved` is for stored takes and settings: those from before the clean-up switch
    always had clean-up on. New requests (saved=False) leave a missing switch off.
    """
    o = dict(opts or {})
    if not o:
        return o
    if "enabled" not in o:
        o["enabled"] = saved
    if "level" not in o:
        # Loudness used to ride on the clean-up switch
        o["level"] = bool(o["enabled"]) and o.get("normalize", "none") != "none"
    if o.get("normalize") in (None, "none"):
        o["normalize"] = "lufs"
    o.setdefault("denoise", False)
    o.setdefault("pro", False)
    o["enhance"] = False  # AI enhance (Resemble) was removed 2026-10-20; old records may still ask for it
    return o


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


# --- repair -------------------------------------------------------------------------

def _run(cmd: list[str], label: str, step: str, progress: Progress | None, cancelled: Callable[[], bool] | None,
         log: Path) -> None:
    """Run a slow tool, polling so Stop can kill it and the UI can show progress."""
    env = {k: v for k, v in os.environ.items() if k not in {"VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME"}}
    t0 = time.time()
    with log.open("w") as fh:
        proc = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env)
        sysmon.track_pid(label, proc.pid)
        try:
            while proc.poll() is None:
                if cancelled and cancelled():
                    proc.terminate()
                    try:
                        proc.wait(3)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()
                    raise Cancelled()
                if progress:
                    progress(step, time.time() - t0)
                time.sleep(0.25)
        finally:
            sysmon.track_pid(label, None)
    if proc.returncode != 0:
        tail = log.read_text(errors="replace").strip().splitlines()[-6:]
        raise RuntimeError(f"{step} failed: " + (" / ".join(tail) or f"exit {proc.returncode}"))


def _denoise(src: Path, dest: Path, atten_db: float, progress: Progress | None,
             cancelled: Callable[[], bool] | None) -> None:
    if not DEEP_FILTER.is_file():
        raise RuntimeError(f"Denoise needs the DeepFilterNet binary at {DEEP_FILTER}")
    work = dest.with_name(f".work-{dest.stem}")
    shutil.rmtree(work, ignore_errors=True)
    (work / "out").mkdir(parents=True)
    try:
        # Same chain as src/tools/voice-clean.sh: 70 Hz high-pass, 48 kHz mono, delay-compensated
        _ffmpeg(["-y", "-i", str(src), "-af", "highpass=f=70", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
                 str(work / "take.wav")])
        _run([str(DEEP_FILTER), "-D", "-a", f"{atten_db:g}", "-o", str(work / "out"), str(work / "take.wav")],
             "denoise", "denoise", progress, cancelled, work / "log.txt")
        out = work / "out" / "take.wav"
        if not out.is_file():
            raise RuntimeError("Denoise produced no file")
        shutil.move(str(out), dest)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _pro(src: Path, dest: Path, amount: float, progress: Progress | None,
         cancelled: Callable[[], bool] | None) -> None:
    work = dest.with_name(f".work-{dest.stem}")
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    try:
        # Level (if on) re-gains afterwards; -16 keeps a pro-only take at the usual voice level
        _run([sys.executable, str(PRO_VOICE), str(src), str(dest), "--no-denoise", "--amount", f"{amount:g}", "--lufs", "-16"],
             "pro voice", "pro", progress, cancelled, work / "log.txt")
        if not dest.is_file():
            raise RuntimeError("Pro voice produced no file")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def repair_keys(opts: dict) -> list[str]:
    """Cache keys of the repair steps `opts` asks for, in order: e.g. ["dn50", "dn50-pro100"]."""
    keys = []
    if opts.get("denoise"):
        keys.append(f"dn{int(round(float(opts.get('denoise_db', 50))))}")
    if opts.get("pro"):
        keys.append(f"pro{int(round(float(opts.get('pro_amount', 1.0)) * 100))}")
    return ["-".join(keys[: i + 1]) for i in range(len(keys))]


def repair(src: Path, dest_stem: Path, opts: dict, cache: dict, info: dict,
           progress: Progress | None = None, cancelled: Callable[[], bool] | None = None) -> Path:
    """Denoise and/or pro-polish `src`, reusing cached results. Returns the file to continue from.

    `cache` maps a step key ("dn50", "pro100", "dn50-pro100") to a file name next to dest_stem;
    new results are added to it so the caller can record them.
    """
    keys = [k.rsplit("-", 1)[-1] for k in repair_keys(opts)]
    cur = src
    timings = info.setdefault("timings", {})
    for i, step in enumerate(keys):
        key = "-".join(keys[: i + 1])
        name = cache.get(key)
        path = dest_stem.with_name(name) if name else None
        if path and path.is_file():
            info["steps"].append("denoise" if step.startswith("dn") else "pro")
            info.setdefault("cached", []).append(key)
            cur = path
            continue
        path = dest_stem.with_name(f"{dest_stem.name}.{key}.wav")
        t0 = time.time()
        if step.startswith("dn"):
            _denoise(cur, path, float(opts.get("denoise_db", 50)), progress, cancelled)
            info["steps"].append("denoise")
            timings["denoise"] = round(time.time() - t0, 2)
        else:
            _pro(cur, path, float(opts.get("pro_amount", 1.0)), progress, cancelled)
            info["steps"].append("pro")
            timings["pro"] = round(time.time() - t0, 2)
        cache[key] = path.name
        cur = path
    return cur


# --- the whole chain -------------------------------------------------------------------

def process(src: Path, dest_stem: Path, opts: dict, cache: dict | None = None,
            progress: Progress | None = None, cancelled: Callable[[], bool] | None = None) -> dict:
    """Apply the chain to the raw take at `src`; write `dest_stem`.<format>."""
    opts = resolve(opts)
    info: dict = {"steps": []}
    start = repair(src, dest_stem, opts, cache if cache is not None else {}, info, progress, cancelled)
    if cancelled and cancelled():
        raise Cancelled()

    audio, sr = sf.read(str(start), dtype="float32", always_2d=False)
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    clean = bool(opts.get("enabled", False))
    level = bool(opts.get("level", False))
    info["clean"] = clean
    info["level"] = level
    info["repair"] = {"denoise": bool(opts.get("denoise")), "pro": bool(opts.get("pro"))}
    if progress and (clean or level):
        progress("clean" if clean else "level", 0)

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

    norm = opts.get("normalize", "lufs") if level else "none"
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
        if norm in ("lufs", "dynamic"):
            if norm == "dynamic":
                # Even out quiet and loud passages first; the linear pass below sets the target
                evened = tmp.with_name(tmp.stem + ".even.wav")
                try:
                    _ffmpeg(["-y", "-i", str(tmp), "-af", EVEN_OUT, "-c:a", "pcm_f32le", str(evened)])
                    audio, _ = sf.read(str(evened), dtype="float32", always_2d=False)
                finally:
                    evened.unlink(missing_ok=True)
                sf.write(str(tmp), audio, sr, subtype="FLOAT")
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
            info["steps"].append(f"loudness {target:g}" + (" (even)" if norm == "dynamic" else ""))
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
    info["lufs"] = measure_lufs(dest)
    return info
