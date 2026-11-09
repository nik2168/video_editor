"""Build the SFX stem for a launch-film video. This is the template from the launch-film-video skill; the cue list below is the
sonnet-5-5-launch example.

Setup: copy this file into <project>/assets/sfx/ next to the Pixabay files (sparkle.mp3, chime.mp3, whoosh-short.mp3,
impact-bass-1.mp3 from ~/.claude/skills/media-use/audio/assets/sfx/) and the house bubble.wav, pop-soft/hi/lo.wav and
tick.wav (from any earlier project's assets/sfx/). Then REWRITE the cue list for the new video's timings.
DUR must match the root data-duration.

The reference (ElevenAgents launch film) puts a small UI sound on nearly every visual event, about 2 per second.
This script synthesizes that kind of UI kit and mixes every cue into one stem.
Cue times are global seconds and match the GSAP timings in compositions/*.html.

Kit:
- Synthesized: glass-tick, ui-click, key-soft, swish, swish-soft, rise, fall, tick-up, bloop, sub-hit, air-swell.
- Pixabay (media-use kit): sparkle, chime, whoosh-short, bubble, pop-*, impact-bass-1.

Run with any Python that has numpy and scipy (e.g. tools/.venv-enhance/bin/python):
    python assets/sfx/build-sfx.py
Writes assets/sfx/kit/*.wav and assets/sfx/sfx-stem.wav (48 kHz stereo, 39.0 s).
"""

import os
import subprocess

import numpy as np
import scipy.io.wavfile as wf
import scipy.signal as ss

SR = 48000
DUR = 39.0
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")
os.makedirs(KIT, exist_ok=True)
rng = np.random.default_rng(7)  # seeded: the stem is reproducible


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    b, a = ss.butter(order, [lo / (SR / 2), hi / (SR / 2)], "band")
    return ss.lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = ss.butter(order, f / (SR / 2), "high")
    return ss.lfilter(b, a, x)


def lp(x, f, order=2):
    b, a = ss.butter(order, f / (SR / 2), "low")
    return ss.lfilter(b, a, x)


def norm(x, peak=0.9):
    return x / (np.abs(x).max() + 1e-9) * peak


def sweep_noise(d, f0, f1, width=0.9):
    """Noise through a band-pass whose centre glides f0 → f1 (block-wise, 10 ms blocks with overlap-add)."""
    n = int(d * SR)
    out = np.zeros(n)
    noise = rng.standard_normal(n + 2048)
    blk = 480
    win = np.hanning(blk * 2)
    for s in range(0, n, blk):
        frac = s / max(1, n - 1)
        fc = f0 * (f1 / f0) ** frac
        lo, hi = fc / (1 + width), min(fc * (1 + width), SR / 2 - 100)
        seg = bp(noise[s : s + blk * 2], lo, hi)
        e = min(n, s + blk * 2)
        out[s:e] += (seg * win)[: e - s]
    return out


def synth():
    k = {}
    t = t_axis(0.09)
    k["glass-tick"] = norm((np.sin(2 * np.pi * 3200 * t) + 0.35 * np.sin(2 * np.pi * 5150 * t) + 0.18 * np.sin(2 * np.pi * 7900 * t))
                           * np.exp(-t / 0.012) * np.minimum(1, t / 0.0008))
    t = t_axis(0.04)
    k["ui-click"] = norm(bp(rng.standard_normal(len(t)), 1800, 9000) * np.exp(-t / 0.004)
                         + 0.5 * np.sin(2 * np.pi * 1400 * t) * np.exp(-t / 0.006))
    t = t_axis(0.05)
    k["key-soft"] = norm(hp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.005)
                         + 0.6 * np.sin(2 * np.pi * 850 * t) * np.exp(-t / 0.009), 0.6)
    d = 0.42
    t = t_axis(d)
    k["swish"] = norm(sweep_noise(d, 700, 4200) * np.sin(np.pi * t / d) ** 2)
    d = 0.6
    t = t_axis(d)
    k["swish-soft"] = norm(sweep_noise(d, 380, 1900, 0.7) * np.sin(np.pi * t / d) ** 2, 0.8)
    d = 0.5
    t = t_axis(d)
    ph = 2 * np.pi * (420 * t + 0.5 * (480 / d) * t**2)
    k["rise"] = norm((np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.sin(np.pi * t / d) ** 1.5, 0.7)
    d = 0.9
    t = t_axis(d)
    ph = 2 * np.pi * (880 * t - 0.5 * (460 / d) * t**2)
    k["fall"] = norm((np.sin(ph) + 0.2 * np.sin(2 * ph)) * np.sin(np.pi * t / d) ** 1.5, 0.6)
    # counter ticks: 14 ticks, easing out like the 0→56 count, pitch rising
    d = 0.62
    x = np.zeros(int(d * SR))
    for i in range(14):
        u = i / 13
        ts = 0.5 * (1 - (1 - u) ** 2)
        f = 1700 + 1600 * u
        tt = t_axis(0.03)
        blip = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.006)
        s = int(ts * SR)
        x[s : s + len(blip)] += blip * (0.55 + 0.45 * u)
    k["tick-up"] = norm(x, 0.7)
    # soft bloop: pitch jumps 280 → 640 Hz in 40 ms
    d = 0.14
    t = t_axis(d)
    f = 280 + 360 * (1 - np.exp(-t / 0.018))
    ph = 2 * np.pi * np.cumsum(f) / SR
    k["bloop"] = norm(np.sin(ph) * np.exp(-t / 0.045) * np.minimum(1, t / 0.002))
    # sub hit: 58 → 41 Hz drop, the reference's dominant 20–80 Hz energy
    d = 1.9
    t = t_axis(d)
    f = 41 + 17 * np.exp(-t / 0.25)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, t / 0.03) * np.exp(-t / 0.62)
    k["sub-hit"] = norm((np.sin(ph) + 0.15 * np.sin(2 * ph)) * env)
    # air swell: low-passed noise rising into a cut (reverse-swell feel)
    d = 1.1
    t = t_axis(d)
    k["air-swell"] = norm(lp(sweep_noise(d, 300, 2400, 0.8), 5000) * (t / d) ** 2.2 * np.minimum(1, (d - t) / 0.03), 0.8)
    for name, x in k.items():
        wf.write(os.path.join(KIT, name + ".wav"), SR, (x * 32767).astype(np.int16))
    return k


def load_media(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


kit = synth()
for name in ["sparkle.mp3", "chime.mp3", "whoosh-short.mp3", "bubble.wav", "pop-soft.wav", "pop-hi.wav", "pop-lo.wav",
             "impact-bass-1.mp3", "tick.wav"]:
    kit[os.path.splitext(name)[0]] = load_media(os.path.join(HERE, name))

# (global time s, sound, gain in dB, pan -1..1)
C = []


def cue(t, s, db=0.0, pan=0.0):
    C.append((t, s, db, pan))


def keys(times, db=-16.0):
    for i, t in enumerate(times):
        cue(t, "key-soft", db + (-2 if i % 3 == 1 else 0), ((i * 37) % 11 - 5) / 20)


# ---------- open.html ----------
cue(0.00, "sub-hit", -4)
cue(0.02, "glass-tick", -14)
cue(1.18, "sparkle", -18)
cue(1.08, "swish-soft", -20, -0.2)
cue(2.30, "swish", -17, 0.2)
cue(2.50, "whoosh-short", -12)
cue(2.55, "swish-soft", -18)
cue(2.70, "bloop", -12)
keys([2.76 + i * 0.03 for i in range(6)], -18)
cue(3.02, "swish", -14)
keys([3.16 + i * 0.075 for i in range(9)], -17)
cue(3.60, "glass-tick", -18)
cue(3.86, "swish", -15)
cue(3.95, "whoosh-short", -15)
cue(4.18, "glass-tick", -15)
cue(4.30, "glass-tick", -19, -0.4)
cue(4.38, "glass-tick", -19, 0.4)
for i, t in enumerate([4.55, 4.60, 4.65, 4.70]):
    cue(t, "tick", -17, (-0.5, 0.5, -0.3, 0.3)[i])
cue(4.46, "ui-click", -20)
cue(5.24, "swish-soft", -15)
cue(5.73, "glass-tick", -17)
cue(5.78, "rise", -20)
cue(6.05, "glass-tick", -17)
cue(6.28, "whoosh-short", -13)
cue(6.10, "air-swell", -14)
cue(6.80, "sparkle", -17)
cue(7.22, "swish", -14)
cue(7.30, "air-swell", -16)
cue(7.42, "sub-hit", -7)
keys([6.9 + i * 0.065 for i in range(11)] + [7.8 + i * 0.055 for i in range(5)], -15)
cue(8.12, "swish", -15)
cue(8.42, "bloop", -14)
keys([8.21 + i * 0.05 for i in range(3)] + [8.44 + i * 0.05 for i in range(8)] + [9.06 + i * 0.055 for i in range(11)], -16)
cue(9.92, "ui-click", -10)
cue(9.93, "bloop", -16)
cue(10.04, "swish-soft", -16)

# ---------- data.html ----------
cue(10.34, "whoosh-short", -18)
cue(10.42, "glass-tick", -14)
cue(11.05, "rise", -19)
cue(11.15, "tick", -18)
cue(12.30, "bloop", -12)
cue(12.36, "tick-up", -14)
cue(12.84, "glass-tick", -12)
cue(12.85, "pop-hi", -12)
cue(12.84, "sub-hit", -9)
cue(13.72, "bloop", -13)
cue(13.76, "tick", -18)
cue(14.90, "rise", -20)
cue(15.00, "pop-soft", -12)
cue(15.86, "pop-lo", -11)
cue(16.30, "whoosh-short", -15)
cue(16.60, "swish-soft", -17)
cue(16.66, "ui-click", -14)
for i, t in enumerate([16.82, 16.89, 16.96, 17.03]):
    cue(t, "bloop", -14, (-0.45, -0.15, 0.15, 0.45)[i])
cue(17.02, "tick", -17, -0.45)
cue(17.09, "tick", -17, -0.15)
cue(17.12, "glass-tick", -15, -0.15)
cue(18.24, "ui-click", -14, 0.45)
cue(20.28, "pop-soft", -12, 0.15)
cue(20.33, "pop-soft", -12, 0.45)
cue(20.92, "rise", -19)
cue(20.95, "whoosh-short", -14)
cue(21.30, "bloop", -12)
cue(22.30, "swish-soft", -16)
for i, t in enumerate([22.62, 22.68, 22.74]):
    cue(t, "glass-tick", -19, (-0.4, 0, 0.4)[i])
for i, t in enumerate([23.38, 23.51, 23.64]):
    cue(t, "bloop", -13, (-0.4, 0, 0.4)[i])
cue(23.95, "swish", -16)
cue(24.24, "sub-hit", -7)
cue(24.25, "pop-lo", -10)
cue(24.28, "sparkle", -19)
cue(25.50, "rise", -19)
cue(25.62, "whoosh-short", -14)
cue(25.85, "swish-soft", -19)
cue(26.58, "bloop", -12, -0.3)
cue(26.62, "tick", -18, -0.3)
cue(26.84, "pop-hi", -12)
cue(27.20, "swish-soft", -17)
cue(27.25, "fall", -18)
cue(28.25, "sub-hit", -8)
cue(28.26, "bloop", -11, 0.2)
cue(28.73, "tick", -17, 0.2)
cue(29.98, "swish", -14)
cue(30.36, "bubble", -9, -0.35)
cue(30.37, "pop-lo", -14, -0.35)
cue(30.50, "bubble", -9, 0.35)
cue(30.51, "pop-lo", -14, 0.35)
cue(30.96, "pop-hi", -11)
cue(30.97, "ui-click", -16)
cue(31.00, "bloop", -15)
cue(32.60, "pop-soft", -14, -0.35)
cue(32.97, "pop-soft", -14, 0.35)
cue(33.28, "bubble", -10, -0.35)
cue(33.34, "bubble", -10, 0.35)
cue(33.30, "swish-soft", -16)

# ---------- close.html ----------
cue(33.20, "air-swell", -13)
cue(33.72, "swish", -15)
at = [33.9, 33.93, 33.96, 33.99, 34.01, 34.03, 34.06, 34.1, 34.14, 34.18, 34.22, 34.26, 34.3, 34.34, 34.4, 34.5, 34.54, 34.58,
      34.62, 34.66, 34.7, 34.74, 34.78, 34.82, 34.86, 34.9]
keys([a for i, a in enumerate(at) if "Will you switch to Sonnet?"[i] != " "], -16)
cue(34.98, "swish", -14)
cue(35.02, "glass-tick", -15)
keys([35.47 + i * 0.042 for i, ch in enumerate("Let me know in comments") if ch != " "], -19)
cue(36.10, "swish", -15)
cue(36.15, "whoosh-short", -11)
cue(36.50, "swish-soft", -14)
cue(36.84, "impact-bass-1", -20)
cue(36.84, "sub-hit", -8)
cue(36.88, "sparkle", -17)
cue(37.30, "swish-soft", -21)
cue(37.72, "chime", -18)
cue(38.00, "bloop", -12)
cue(38.02, "ui-click", -16)

# ---------- mix ----------
N = int(DUR * SR)
L = np.zeros(N)
R = np.zeros(N)
for t, s, db, pan in C:
    x = kit[s] * 10 ** (db / 20)
    i0 = int(round(t * SR))
    if i0 >= N:
        continue
    x = x[: N - i0]
    a = (pan + 1) * np.pi / 4
    L[i0 : i0 + len(x)] += x * np.cos(a) * np.sqrt(2)
    R[i0 : i0 + len(x)] += x * np.sin(a) * np.sqrt(2)
st = np.stack([L, R], 1)
peak = np.abs(st).max()
if peak > 0.95:
    st *= 0.95 / peak
wf.write(os.path.join(HERE, "sfx-stem.wav"), SR, (st * 32767).astype(np.int16))
print(f"{len(C)} cues, {len(C) / DUR:.1f}/s, peak {20 * np.log10(peak + 1e-9):.1f} dBFS")
