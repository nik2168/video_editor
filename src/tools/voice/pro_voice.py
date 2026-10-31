"""Auto "sound engineer" for a spoken voice: measure its tone, EQ it toward a broadcast voice curve.

    .venv/bin/python src/tools/voice/pro_voice.py <in audio> <out.wav> [--amount 1.0] [--lufs -14]

1. denoise (DeepFilterNet, same as voice-clean.sh)
2. measure the voice's long-term average spectrum (speech frames only) in 1/3-octave bands
3. target = ANSI S3.5 standard speech spectrum + broadcast tilt (-2 dB mud, +2 dB presence)
4. EQ = target - voice, smoothed over ~1.7 octaves, capped at +-4 dB, no boosts above where the real content stops;
   two measure/correct passes so the result actually lands on the curve
5. compressor (3:1, ~4 dB on peaks), de-esser, loudness to --lufs with a -1 dBTP ceiling
Prints the EQ it chose. --amount scales the EQ (0.6 = gentler).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from pedalboard import Compressor, HighpassFilter, PeakFilter, Pedalboard

TOOLS = Path(__file__).resolve().parents[1]
SR = 48000
# ANSI S3.5-1997 standard speech spectrum, normal effort: 1/3-octave spectrum level (dB per Hz).
# 125 Hz is not in the table; 2 dB under 160 Hz keeps the bass close to natural.
ANSI = {125: 30.4, 160: 32.41, 200: 34.48, 250: 34.75, 315: 33.98, 400: 34.59, 500: 34.27, 630: 32.06,
        800: 28.30, 1000: 25.01, 1250: 23.00, 1600: 20.15, 2000: 17.32, 2500: 13.18, 3150: 11.55,
        4000: 9.33, 5000: 5.31, 6300: 2.59, 8000: 1.13}
TILT = {250: -2, 315: -2, 400: -2, 2500: 1, 3150: 2, 4000: 2, 5000: 2}  # broadcast voice: less mud, more presence
BANDS = np.array(sorted(ANSI))
EQ_AT = [125, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000]  # 2/3-octave spacing
EQ_Q = 2.1  # ~2/3 octave wide, so neighbours overlap smoothly
MAX_DB = 4.0


def ffmpeg(*args: str) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", *args], capture_output=True, text=True, check=True).stderr


def speech_frames(x: np.ndarray, n: int = 4096) -> np.ndarray:
    frames = x[: len(x) // n * n].reshape(-1, n)
    rms = 20 * np.log10(np.sqrt(np.mean(frames ** 2, axis=1)) + 1e-12)
    return frames[rms > rms.max() - 30]  # drop pauses and room tone


def ltas(x: np.ndarray) -> np.ndarray:
    """dB power per 1/3-octave band (band level, not per Hz)."""
    f = speech_frames(x)
    p = np.mean(np.abs(np.fft.rfft(f * np.hanning(f.shape[1]))) ** 2, axis=0)
    hz = np.fft.rfftfreq(f.shape[1], 1 / SR)
    return np.array([10 * np.log10(p[(hz >= c * 2 ** -(1 / 6)) & (hz < c * 2 ** (1 / 6))].sum() + 1e-20) for c in BANDS])


def target_for(measured: np.ndarray) -> np.ndarray:
    band = np.array([ANSI[c] + 10 * np.log10(0.2316 * c) + TILT.get(c, 0) for c in BANDS])  # per-Hz -> band level
    return band + np.median(measured - band)  # same overall level; only the tone balance is compared


def content_top(x: np.ndarray) -> float:
    """Highest frequency within 45 dB of the loudest part of the spectrum (mic/codec roll-off)."""
    f = speech_frames(x)
    db = 10 * np.log10(np.mean(np.abs(np.fft.rfft(f * np.hanning(f.shape[1]))) ** 2, axis=0) + 1e-20)
    db = np.convolve(db, np.ones(16) / 16, mode="same")
    return np.flatnonzero(db > db.max() - 45)[-1] * SR / f.shape[1]


def eq_gains(x: np.ndarray, top: float) -> dict[int, float]:
    m = ltas(x)
    gap = target_for(m) - m
    # ~1.7-octave smoothing: correct the broad tone balance, not the vowels of this particular take
    gap = np.convolve(np.pad(gap, 2, mode="edge"), np.array([1, 2, 3, 2, 1]) / 9, mode="valid")
    g = {c: float(np.interp(np.log2(c), np.log2(BANDS), gap)) for c in EQ_AT}
    return {c: float(np.clip(v, -MAX_DB, 0 if c > top * 0.8 else MAX_DB)) for c, v in g.items()}  # no boosting hiss


def apply_eq(x: np.ndarray, gains: dict[int, float]) -> np.ndarray:
    return Pedalboard([PeakFilter(cutoff_frequency_hz=c, gain_db=g, q=EQ_Q) for c, g in gains.items() if abs(g) > 0.1])(x, SR)


def loudnorm(src: Path, dst: Path, lufs: float) -> None:
    flt = f"deesser=i=0.8:m=0.7:f=0.45,loudnorm=I={lufs}:TP=-1:LRA=9"
    log = ffmpeg("-i", str(src), "-af", flt + ":print_format=json", "-f", "null", "-")
    m = json.loads(log[log.rindex("{"): log.rindex("}") + 1])
    ffmpeg("-i", str(src), "-af",
           f"{flt}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
           f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
           "alimiter=limit=0.89:attack=2:release=60:level=false",
           "-ar", str(SR), "-c:a", "pcm_s24le", str(dst))
    # peaky takes make linear loudnorm settle under the target to respect the ceiling: top up, limit the few peaks
    got = float(ffmpeg("-i", str(dst), "-af", "ebur128", "-f", "null", "-").rsplit(" I:", 1)[1].split("LUFS")[0])
    if got < lufs - 0.3:
        tmp = dst.with_suffix(".tmp.wav")
        ffmpeg("-i", str(dst), "-af", f"volume={lufs - got:.2f}dB,alimiter=limit=0.85:attack=1:release=50:level=false",
               "-ar", str(SR), "-c:a", "pcm_s24le", str(tmp))
        tmp.replace(dst)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--amount", type=float, default=1.0)
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--no-denoise", action="store_true", help="input is already denoised (voice-clean.sh --pro)")
    a = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        ffmpeg("-i", a.src, "-af", "highpass=f=70", "-ar", str(SR), "-ac", "1", str(tmp / "in.wav"))
        if a.no_denoise:
            x, _ = sf.read(tmp / "in.wav", dtype="float32")
        else:
            subprocess.run([str(TOOLS / "deep-filter"), "-D", "-a", "50", "-o", str(tmp / "dfn"), str(tmp / "in.wav")],
                           capture_output=True, check=True)
            x, _ = sf.read(tmp / "dfn" / "in.wav", dtype="float32")
        x = HighpassFilter(cutoff_frequency_hz=80)(x, SR)
        top = content_top(x)

        total = {c: 0.0 for c in EQ_AT}
        y = x
        for _ in range(2):  # measure, correct, re-measure the residual
            g = eq_gains(y, top)
            total = {c: float(np.clip(total[c] + g[c], -MAX_DB, MAX_DB)) for c in EQ_AT}
            y = apply_eq(x, total)
        total = {c: round(v * a.amount, 1) for c, v in total.items()}
        y = apply_eq(x, total)

        s = speech_frames(y)
        peak_db = float(np.percentile(20 * np.log10(np.sqrt(np.mean(s ** 2, axis=1)) + 1e-12), 95))
        y = Compressor(threshold_db=peak_db - 6, ratio=3, attack_ms=10, release_ms=120)(y, SR)  # ~4 dB on peaks
        sf.write(tmp / "eq.wav", y, SR, subtype="FLOAT")
        loudnorm(tmp / "eq.wav", Path(a.dst), a.lufs)

        before, after = ltas(x), ltas(apply_eq(x, total))
        tgt = target_for(before)
        print(f"content stops at ~{top / 1000:.1f} kHz (no boosts above it)")
        print("EQ chosen:  " + "  ".join(f"{c if c < 1000 else f'{c / 1000:g}k'} {v:+.1f}" for c, v in total.items()))
        keep = (BANDS >= 100) & (BANDS <= min(top, 9000))
        print(f"off target (avg |dB|, 100 Hz-{min(top, 9000) / 1000:.0f} kHz): before {np.abs(before - tgt)[keep].mean():.1f}  "
              f"after {np.abs(after - tgt)[keep].mean():.1f}")


if __name__ == "__main__":
    main()
