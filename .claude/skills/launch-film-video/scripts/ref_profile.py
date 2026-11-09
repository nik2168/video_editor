"""Profile a mix: voice pitch, voice vs bed balance, bed band balance, beat strength, SFX density.

    python ref_profile.py <mix.wav> <voice_sep.wav> [resid_out.wav]

<voice_sep.wav> is DeepFilterNet's output for <mix.wav> (`deep-filter -D`). The residual (mix minus scaled voice)
approximates music + SFX. Use it on the reference and on your own render to compare them like for like.
"""
import sys

import numpy as np
import scipy.io.wavfile as wf
import scipy.signal as ss


def load(p):
    sr, x = wf.read(p)
    x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(1)
    if np.abs(x).max() > 2:
        x /= 32768
    return sr, x


def rms(x):
    return 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9)


sr, a = load(sys.argv[1])
_, v = load(sys.argv[2])
n = min(len(a), len(v))
a, v = a[:n], v[:n]
g = np.dot(a, v) / np.dot(v, v)
r = a - g * v
if len(sys.argv) > 3:
    wf.write(sys.argv[3], sr, (r * 32767).clip(-32768, 32767).astype(np.int16))

print(f"voice {rms(g * v):.1f} dB | music+sfx {rms(r):.1f} dB | voice minus bed {rms(g * v) - rms(r):+.1f} dB")

# voice pitch (autocorrelation on voiced 40 ms frames)
f0s = []
vv = ss.resample_poly(g * v, 1, 3)
s3 = sr // 3
win, hop = int(0.04 * s3), int(0.02 * s3)
for i in range(0, len(vv) - win, hop):
    fr = vv[i : i + win]
    if rms(fr) < -35:
        continue
    fr = fr - fr.mean()
    ac = np.correlate(fr, fr, "full")[len(fr) - 1 :]
    lo, hi = int(s3 / 400), int(s3 / 70)
    k = lo + np.argmax(ac[lo:hi])
    if ac[k] > 0.5 * ac[0]:
        f0s.append(s3 / k)
if f0s:
    print(f"voice f0 median {np.median(f0s):.0f} Hz (~105 male narrator, ~200 female)")

# bed band balance, relative dB (the reference launch film: 20–80 Hz dominant by ~8 dB)
f, t, Z = ss.stft(r, sr, nperseg=2048, noverlap=2048 - 480)
P = np.abs(Z) ** 2
bands = [(20, 80), (80, 250), (250, 1000), (1000, 4000), (4000, 12000)]
e = np.array([P[(f >= lo) & (f < hi)].sum() for lo, hi in bands])
print("bed bands 20-80/80-250/250-1k/1-4k/4-12k (dB rel):", np.round(10 * np.log10(e / e.sum()), 1))

# beat strength of the bed (spectral-flux autocorrelation; <0.15 = no strong beat, drums ≈ 0.5+)
M = np.log1p(100 * np.abs(Z))
flux = np.maximum(0, np.diff(M, axis=1)).sum(0)
flux = np.maximum(flux - ss.medfilt(flux, 31), 0)
x = flux - flux.mean()
ac = np.correlate(x, x, "full")[len(x) - 1 :]
ac /= ac[0] + 1e-9
fps = sr / 480
lags = np.arange(int(fps * 60 / 180), int(fps * 60 / 60))
best = lags[np.argmax(ac[lags])]
print(f"beat strength {ac[best]:.2f} at ~{60 * fps / best:.0f} bpm")

# SFX density: high-passed transient onsets per second
b, aa = ss.butter(2, 2000 / (sr / 2), "high")
rh = ss.lfilter(b, aa, r)
env = np.sqrt(ss.lfilter(np.ones(480) / 480, 1, rh**2))[::480]
d = np.maximum(0, np.diff(20 * np.log10(env + 1e-6)))
pk, _ = ss.find_peaks(d, height=6, distance=15)
print(f"transients {len(pk)} in {n / sr:.1f} s = {len(pk) / (n / sr):.1f}/s")
