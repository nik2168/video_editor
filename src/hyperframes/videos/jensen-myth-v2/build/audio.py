"""Sound for jensen-myth-v2: a synthesized trap bed with drop-downs and boosts, foley on every visual
action, the voice on top - mixed and mastered to -14 LUFS -> assets/mix.wav (stems in build/stems/).

    ../../../../.venv/bin/python build/audio.py      (from the project root, after build/build.py)

All times come from build/events.json (written by build.py), so every hit sits on its frame.
"""
import json, os, subprocess
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from pedalboard import Pedalboard, Reverb, Compressor, Limiter

SR = 48000
EV = json.load(open("build/events.json"))
T, WORDS = EV["T"], EV["words"]
END = T["end"]
N = int((END + 0.2) * SR)
rng = np.random.default_rng(1234)
os.makedirs("build/stems", exist_ok=True)

# ------------------------------------------------------------------ dsp helpers
def tt(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, order=4):
    f = np.atleast_1d(f)
    sos = butter(order, f if len(f) > 1 else f[0], btype=kind, fs=SR, output="sos")
    return sosfilt(sos, x, axis=0)
def lp(x, f): return filt(x, "lowpass", f)
def hp(x, f): return filt(x, "highpass", f)
def bp(x, lo, hi): return filt(x, "bandpass", [lo, hi], 2)
def noise(d): return rng.standard_normal(int(d * SR))
def sat(x, drive): return np.tanh(x * drive) / np.tanh(drive)
def st(x, pan=0.0):
    x = np.asarray(x, np.float32)
    if x.ndim == 2: return x
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l * 1.414, x * r * 1.414], 1)
def place(buf, t, x, gain_db=0.0):
    if t is None or t >= END + 0.2: return
    x = st(x) * (10 ** (gain_db / 20))
    s = int(round(t * SR))
    if s < 0: x, s = x[-s:], 0
    n = min(len(x), len(buf) - s)
    if n > 0: buf[s:s + n] += x[:n]
def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"assets/sfx/{name}", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def trim(x, d, fade=0.05):
    x = x[:int(d * SR)].copy(); f = int(fade * SR)
    if f and len(x) > f: x[-f:] *= np.linspace(1, 0, f)[:, None] if x.ndim == 2 else np.linspace(1, 0, f)
    return x
def reverb(x, room=0.6, wet=0.35, damp=0.5):
    return Pedalboard([Reverb(room_size=room, wet_level=wet, dry_level=1 - wet * 0.6, damping=damp, width=1.0)])(st(x).T.copy(), SR).T
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)

# ------------------------------------------------------------------ instruments (808-style kit + tonal)
def kick(v=1.0):
    t = tt(0.45); f = 48 + 110 * np.exp(-t / 0.028)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.26)
    click = hp(noise(0.006), 2500) * 0.5
    body[:len(click)] += click
    return sat(body * v, 1.6)
def bass808(f, d, glide=None):
    t = tt(d); fr = f * (1 + 0.7 * np.exp(-t / 0.022))
    if glide: fr = fr * np.where(t > d * 0.55, (glide / f) ** np.clip((t - d * 0.55) / (d * 0.3), 0, 1), 1)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.75)
    x = sat(x * 1.0, 2.4)
    r = int(0.03 * SR); x[-r:] *= np.linspace(1, 0, r)
    a = int(0.002 * SR); x[:a] *= np.linspace(0, 1, a)
    return x
def clap():
    x = np.zeros(int(0.4 * SR))
    for k, o in enumerate((0, 0.011, 0.023)):
        b = bp(noise(0.012), 900, 3200) * np.exp(-tt(0.012) / 0.004) * (0.8 + 0.2 * k)
        s = int(o * SR); x[s:s + len(b)] += b
    tail = bp(noise(0.35), 900, 3500) * np.exp(-tt(0.35) / 0.07) * 0.6
    x[int(0.03 * SR):int(0.03 * SR) + len(tail)] += tail[:len(x) - int(0.03 * SR)]
    return x * 1.6
HATF = [205.3, 304.4, 369.6, 522.7, 540.0, 800.0]
def hat(d=0.05, v=1.0):
    t = tt(max(d * 4, 0.06))
    m = sum(np.sign(np.sin(2 * np.pi * f * 1.9 * t)) for f in HATF)
    x = bp(m + noise(len(t) / SR) * 0.6, 7000, 14000) * np.exp(-t / d)
    return x * v * 0.5
def crash(d=1.6): t = tt(d); return hp(noise(d) * 0.7 + sum(np.sign(np.sin(2 * np.pi * f * 2.7 * t)) for f in HATF) * 0.05, 4500) * np.exp(-t / (d * 0.35))
def saw(f, t): return 2 * ((f * t) % 1.0) - 1
def pad(freqs, d):
    t = tt(d); x = np.zeros((len(t), 2))
    for f in freqs:
        for k, c in enumerate((-8, 0, 8)):
            ff = f * 2 ** (c / 1200)
            x[:, k % 2] += saw(ff, t + 0.13 * k)
    x = lp(x, 1100) * 0.08
    a, r = int(0.35 * SR), int(0.5 * SR)
    env = np.ones(len(t)); env[:a] = np.linspace(0, 1, a); env[-r:] *= np.linspace(1, 0, r)
    return x * env[:, None]
def bell(f, d=0.9):
    t = tt(d); idx = 2.4 * np.exp(-t / 0.18)
    return np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t / 0.32) * 0.5
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

# ------------------------------------------------------------------ fx instruments
def boom(d=2.6, f0=70, f1=27):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t / 0.35)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 1.0)
    hit = lp(noise(d), 500) * np.exp(-t / 0.18) * 0.9
    crack = bp(noise(0.08), 800, 5000) * np.exp(-tt(0.08) / 0.02) * 0.6
    x = sat(sub * 1.2 + hit, 2.0); x[:len(crack)] += crack
    return reverb(x, 0.85, 0.25, 0.3)
def whip(d=0.16, lo=1800, hi=9000, v=1.0):
    x = bp(noise(d), lo, hi) * np.hanning(int(d * SR)) ** 1.5
    return x * v
def whoosh_synth(d=0.5, rise=True):
    t = tt(d); n = noise(d)
    lo = bp(n, 300, 1400); hi = bp(n, 1400, 7000)
    p = t / d if rise else 1 - t / d
    x = lo * (1 - p) + hi * p
    return x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * 0.9
def tick(f=2600, d=0.03): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + hp(noise(d), 4000) * np.exp(-t / 0.002) * 0.3) * 0.7
def tock(f=1100, d=0.08): t = tt(d); return np.sin(2 * np.pi * f * t * (1 - 0.15 * t / d)) * np.exp(-t / 0.018) * 0.8
def thump(f=95, d=0.25):
    t = tt(d); fr = f * (1 + 0.8 * np.exp(-t / 0.02))
    return sat(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.07) + lp(noise(d), 1500) * np.exp(-t / 0.015) * 0.5, 1.5)
def riffle(d, rate=55, v=1.0):
    x = np.zeros(int(d * SR)); tk = 0.0
    while tk < d:
        c = bp(noise(0.004), 2000, 7000) * np.hanning(int(0.004 * SR)) * rng.uniform(0.4, 1.0)
        s = int(tk * SR); x[s:s + len(c)] += c[:len(x) - s]
        tk += rng.exponential(1 / rate)
    env = np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 0.5
    return x * env * v
def tear(d=0.4):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * 260)):
        s = rng.integers(0, len(x) - 200); c = bp(noise(0.003), 1200, 6000) * rng.uniform(0.3, 1)
        x[s:s + len(c)] += c
    return x * np.linspace(1, 0.4, len(x))
def boing(f0=330, d=0.6):
    t = tt(d); f = f0 * (1 + 0.28 * np.sin(2 * np.pi * 16 * t) * np.exp(-t / 0.22)) * (1 - 0.15 * t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2) * 0.5
def laser(f0, f1, d):
    t = tt(d); f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(len(t)) * 0.35
def snip():
    return np.concatenate([tick(5200, 0.025), np.zeros(int(0.05 * SR)), tick(4300, 0.03)]) * 1.2
def rev_cymbal(d=0.9): x = crash(1.8)[::-1]; return x[-int(d * SR):]
def riser(d=1.5):
    t = tt(d); p = t / d
    nz = bp(noise(d), 600, 9000) * (p ** 2)
    tone = np.sin(2 * np.pi * np.cumsum(180 * 6 ** p) / SR) * p ** 2 * 0.25
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(4 + 26 * p) / SR)
    return (nz * 0.7 + tone) * trem
def tape_stop(x, s0, d):
    """slow a stereo buffer from s0 to a halt over d seconds (pitch falls), silence after"""
    a = int(s0 * SR); n = int(d * SR)
    seg = x[a:a + int(d * 1.2 * SR)].copy()
    speed = np.linspace(1, 0, n) ** 1.3
    pos = np.cumsum(speed)
    out = np.stack([np.interp(pos, np.arange(len(seg)), seg[:, c]) for c in range(2)], 1)
    out *= np.linspace(1, 0, n)[:, None] ** 0.5
    x[a:a + n] = out; x[a + n:] = 0
    return x

# ------------------------------------------------------------------ music: sections on a beat grid
BEAT = (4.92 - 1.42) / 8            # 137.14 bpm: the 1.42 cut and WRONG both land on downbeats
STEP = BEAT / 4
ROOTS = [mtof(29), mtof(29), mtof(25), mtof(27)]          # F1 F1 Db1 Eb1
CHORDS = [[53, 56, 60], [53, 56, 60], [49, 53, 56], [51, 55, 58]]  # Fm Fm Db Eb (around F3)
MOTIF = [[84, None, 80, None, 77, None, 79, 80], [84, None, 82, None, 80, None, 79, None],
         [85, None, 84, None, 80, None, 77, None], [87, None, 85, None, 84, None, 82, 79]]

drums = np.zeros((N, 2)); bass = np.zeros((N, 2)); keys = np.zeros((N, 2)); hats = np.zeros((N, 2))
def steps(anchor, a, b):
    k0 = int(np.ceil((a - anchor) / STEP - 1e-6)); k1 = int(np.floor((b - anchor) / STEP - 1e-6))
    return [(k, anchor + k * STEP) for k in range(k0, k1 + 1)]

def groove(anchor, a, b, style):
    kicks = []
    for k, t0 in steps(anchor, a, b):
        bar, s = k // 16, k % 16
        odd = bar % 2
        if style in ("full", "boost", "final"):
            if s in ((0, 10) if not odd else (0, 3, 10, 14)): kicks.append((t0, bar))
            if s == 8: place(drums, t0, reverb(clap(), 0.4, 0.2), -4)
            hat_on = (s % 2 == 0) or style == "boost" or (odd and s >= 12)
            if hat_on: place(hats, t0, hat(0.035, 1.0 if s % 4 == 0 else 0.6), -2)
            if style == "boost" and s == 6: place(hats, t0, hat(0.22, 0.8), -6)
        elif style == "intro" and s % 2 == 0:
            place(hats, t0, hat(0.03, 0.8 if s % 4 == 0 else 0.5), -4)
        elif style == "low" and s in (0, 10):
            kicks.append((t0, bar))
    for i, (t0, bar) in enumerate(kicks):
        place(drums, t0, kick(), 0)
        nxt = kicks[i + 1][0] if i + 1 < len(kicks) else min(b, t0 + BEAT * 4)
        d = max(0.12, min(nxt, b) - t0)
        root = ROOTS[bar % 4]
        glide = ROOTS[(bar + 1) % 4] if (bar % 4 == 3 and nxt - t0 > BEAT) else None
        place(bass, t0, bass808(root, d, glide), -3 if style != "low" else -7)
    return kicks

def harmony(anchor, a, b, bells=True, lvl=0.0):
    for k, t0 in steps(anchor, a, b):
        bar, s = k // 16, k % 16
        if s == 0:
            d = min(16 * STEP, b - t0) + 0.4
            place(keys, t0, pad([mtof(m) for m in CHORDS[bar % 4]], d), -2 + lvl)
        if bells and s % 2 == 0:
            m = MOTIF[bar % 4][s // 2]
            if m: place(keys, t0, reverb(bell(mtof(m)), 0.7, 0.35), -13 + lvl)

A1 = 4.92
groove(A1, 0.0, 1.42, "intro"); harmony(A1, -0.2, 1.42, bells=False, lvl=-3)
groove(A1, 1.42, T["sign"], "full"); harmony(A1, 1.42, T["sign"], bells=True)
groove(A1, T["wrong"], 20.24, "boost"); harmony(A1, T["wrong"], 20.24, bells=True)
harmony(A1, 20.24, T["boost"], bells=False, lvl=-2)               # drop-down 2: pad only under the build
A2 = T["boost"]
groove(A2, A2, T["q"], "boost"); harmony(A2, A2, T["q"], bells=True)
groove(A2, T["q"], T["cta"] - 0.05, "low"); harmony(A2, T["q"], T["cta"], bells=False, lvl=-2)
A3 = T["cta"]
groove(A3, A3, END - 0.35, "final"); harmony(A3, A3, END, bells=True)

beat_bus = drums + bass + hats
# tape stops: the beat falls off a cliff into each drop-down
beat_bus = np.concatenate([tape_stop(beat_bus[:int(T["wrong"] * SR)].copy(), T["sign"] - 0.02, 0.32), beat_bus[int(T["wrong"] * SR):]])
music = beat_bus + keys
# filter automation: closes the bed for the intro, drop-down 2 and the question
def cutoff_at(t):
    pts = [(0, 900), (1.30, 1100), (1.42, 20000), (20.0, 20000), (20.55, 380), (22.85, 1400), (22.91, 20000),
           (T["q"] - 0.02, 20000), (T["q"] + 0.25, 650), (T["cta"] - 0.1, 900), (T["cta"], 20000), (END + 1, 20000)]
    xs, ys = zip(*pts)
    return np.exp(np.interp(t, xs, np.log(ys)))
CUTS_HZ = [250, 600, 1500, 4000, 20000]
versions = [lp(music, c) if c < 20000 else music for c in CUTS_HZ]
tline = np.arange(N) / SR
pos = np.interp(np.log(cutoff_at(tline)), np.log(CUTS_HZ), np.arange(len(CUTS_HZ)))
music_f = np.zeros_like(music)
for i, v in enumerate(versions):
    w = np.clip(1 - np.abs(pos - i), 0, 1)
    music_f += v * w[:, None]
# drop-down 2: the groove ducks out completely under the filter, back on the boost
gate = np.ones(N)
for a, b in ((20.55, 22.91),):
    m = (tline >= a) & (tline < b); gate[m] = 0.0
ramp = (tline >= 20.24) & (tline < 20.55); gate[ramp] = np.linspace(1, 0, ramp.sum())
music_f = music_f * gate[:, None] + (keys * (1 - gate[:, None])) * 0.0 + lp(keys, 1400) * (1 - gate[:, None])

# ------------------------------------------------------------------ voice + ducking
vo, vsr = sf.read("assets/voice/vo-pro.wav", dtype="float32")
if vo.ndim > 1: vo = vo.mean(1)
if vsr != SR:
    raise SystemExit(f"voice sr {vsr} != {SR}")
voice = np.zeros((N, 2)); voice[:len(vo)] += st(vo)[:N]
env = np.sqrt(np.convolve(vo ** 2, np.ones(int(0.03 * SR)) / int(0.03 * SR), "same"))
env = env / (np.percentile(env, 95) + 1e-9)
sm = np.zeros(N); a_att, a_rel = np.exp(-1 / (0.01 * SR)), np.exp(-1 / (0.18 * SR)); y = 0.0
e = np.zeros(N); e[:len(env)] = np.clip(env, 0, 1)
for i in range(0, N, 32):                                   # block-rate envelope follower
    x = e[i]; y = a_att * y + (1 - a_att) * x if x > y else a_rel * y + (1 - a_rel) * x
    sm[i:i + 32] = y
duck = 1 - 0.55 * np.clip(sm, 0, 1)

# ------------------------------------------------------------------ foley / impacts on every visual action
fx = np.zeros((N, 2))
SW, WH, WHS, CK = load("swish.wav"), load("whoosh.mp3"), load("whoosh-short.mp3"), load("cash-register.wav")
CREAK, SONIC, IMP1, FALL = load("creaky-wooden-casket.wav"), load("sonic-boom-massive-sound.wav"), load("impact-bass-1.mp3"), load("fall.wav")
SPARK, KEY, POP = load("sparkle.mp3"), load("key-press.mp3"), load("pop-hi.wav")

# type: a soft air-swish per rising word, a wooden tock per dropping letter
import re
html = open("index.html").read()
for m in re.finditer(r'class="w [^"]*" data-t="([\d.]+)"', html):
    t0 = float(m.group(1)); place(fx, t0 - 0.06, st(whip(0.18, 1500, 7000), rng.uniform(-0.3, 0.3)), -21)
for m in re.finditer(r'class="lt" data-t="([\d.]+)"', html):
    t0 = float(m.group(1)); place(fx, t0 + 0.12, st(tock(rng.uniform(900, 1500)), rng.uniform(-0.4, 0.4)), -24)

C = T["cuts"]
# s1: rack-focus boom on the open, zoom-through into the cut
place(fx, 0.0, boom(2.2, 64, 28), -4)
place(fx, 0.02, whoosh_synth(0.55, rise=False), -16)
place(fx, C["s1"][1] - 0.30, whoosh_synth(0.32), -9); place(fx, C["s1"][1], thump(70, 0.4), -6)
# s2: frame rushes in, shine, ribbon, tunnel, sign
place(fx, C["s2"][0] - 0.02, trim(WHS, 0.5), -10)
place(fx, C["s2"][0] + 0.35, trim(SPARK, 1.2), -20)
place(fx, T["ribbon"] - 0.05, trim(SW, 0.4), -10); place(fx, T["ribbon"] + 0.12, POP, -14)
place(fx, T["pull"] - 0.05, whoosh_synth(0.9, rise=False), -10)
place(fx, T["rings_in"], st(riffle(0.75, 120), -0.3), -6); place(fx, T["rings_in"] + 0.1, st(riffle(0.7, 110), 0.3), -7)
place(fx, T["sign"] - 0.05, trim(SW, 0.35), -8)
place(fx, T["sign_land"], thump(110, 0.35), -3); place(fx, T["sign_land"] + 0.03, trim(CREAK, 1.2), -10)
place(fx, T["sign"] - 0.02, laser(900, 120, 0.32), -20)                       # the beat's tape-stop gets a pitch-fall sweetener
place(fx, T["wrong"] - 0.85, rev_cymbal(0.85), -10)
place(fx, T["wrong"] - 0.75, riser(0.75), -14)
place(fx, T["wrong"], boom(3.0, 75, 26), 0); place(fx, T["wrong"], trim(SONIC, 2.5, 0.8), -12); place(fx, T["wrong"], trim(IMP1, 2.0), -6)
place(fx, T["wrong"] + 0.02, reverb(crash(1.6), 0.8, 0.3), -14)
place(fx, T["wrong"] + 0.12, trim(CREAK[::-1].copy(), 0.9), -16)
# s3: whip in, logo, counter, pill
place(fx, T["s2_whip"] - 0.05, trim(WH, 0.55), -8)
place(fx, T["nvidia3"] - 0.03, POP, -14); place(fx, T["nvidia3"], trim(SPARK, 1.0), -22)
for k in range(16): place(fx, T["n16"] + k * (T["billion16"] - T["n16"]) / 16, tick(1800 + 60 * k), -20)
place(fx, T["billion16"], thump(80, 0.4), -6)
place(fx, T["gaming3"] - 0.04, np.concatenate([laser(600, 600, 0.05), laser(900, 900, 0.05), laser(1350, 1350, 0.07)]), -14)
place(fx, T["s3_out"] - 0.05, whoosh_synth(0.22), -9)
# s4: stack, count, 12x
place(fx, C["s4"][0], thump(60, 0.5), -8)
for k in range(12):
    tk = T["stack0"] + k * (T["stack1"] - T["stack0"]) / 11
    place(fx, tk, thump(90 + 6 * k, 0.22), -8); place(fx, tk, riffle(0.05, 300), -16)
for k in range(24): place(fx, T["n194"] + k * (T["n194_end"] - T["n194"]) / 24, tick(2000 + 40 * k), -22)
place(fx, T["n194_end"], trim(IMP1, 1.6), -9)
place(fx, T["ai"] - 0.03, POP, -16)
place(fx, T["x12_count"] - 0.2, whoosh_synth(0.4, rise=False), -12)
for k in range(12): place(fx, T["x12_count"] + k * (T["x12"] - T["x12_count"]) / 12, tick(mtof(72 + 2 * k), 0.05), -15)
place(fx, T["x12"], boom(2.0, 80, 32), -4); place(fx, T["x12"], trim(IMP1, 2.0), -7)
place(fx, T["s4_out"] - 0.05, whoosh_synth(0.25), -8)
# s5: flip, scan, snip, tear, fall
place(fx, T["bill_in"], st(riffle(0.25, 200), 0.2), -8); place(fx, T["bill_in"] - 0.02, trim(SW, 0.4), -12)
place(fx, T["n92"], laser(700, 2600, T["n92_end"] - T["n92"] + 0.05), -14)
for k in range(18): place(fx, T["n92"] + k * (T["n92_end"] - T["n92"]) / 18, tick(2400, 0.02), -24)
place(fx, T["cents"], snip(), -9)
place(fx, T["nv5"] - 0.03, POP, -15)
place(fx, T["comes"], tear(0.42), -5); place(fx, T["comes"] + 0.25, trim(FALL, 1.2), -14)
place(fx, T["dc5"] - 0.02, trim(SPARK, 1.0), -16)
place(fx, T["s5_out"] - 0.06, whoosh_synth(0.24), -9)
# s6: one man, the phone, the boost, the question, comments
place(fx, C["s6"][0], thump(55, 0.6), -9)
place(fx, T["one"], boing(300), -14)
place(fx, T["phone_up"] - 0.08, whoosh_synth(0.45, rise=True), -9)
t_tick, gap = T["worth"], 0.13
while t_tick < T["bal_end"]:
    place(fx, t_tick, tick(2300, 0.025), -20 if t_tick < T["boost"] else -17)
    t_tick += gap; gap = max(0.035, gap * (0.93 if t_tick < T["boost"] else 0.97))
place(fx, T["boost"] - 1.4, riser(1.4), -9); place(fx, T["boost"] - 0.7, rev_cymbal(0.7), -12)
place(fx, T["boost"], boom(3.0, 72, 26), -1); place(fx, T["boost"], trim(SONIC, 2.2, 0.8), -14)
place(fx, T["boost"] + 0.05, st(riffle(1.6, 70), -0.4), -9); place(fx, T["boost"] + 0.3, st(riffle(1.5, 60), 0.4), -10)
place(fx, T["bal_end"], CK, -4); place(fx, T["bal_end"] + 0.05, trim(SPARK, 1.4), -14)
place(fx, T["q"], trim(FALL, 1.0), -12); place(fx, T["q"] - 0.02, laser(700, 90, 0.35), -18)
place(fx, T["still"], boing(260, 0.7), -13)
place(fx, T["gaming6"] - 0.05, trim(WHS, 0.5), -12)
place(fx, T["company"] - 0.03, boing(420, 0.5), -14); place(fx, T["company"], POP, -12)
place(fx, T["cta"] - 0.6, rev_cymbal(0.6), -14)
place(fx, T["cta"], boom(1.8, 70, 30), -6); place(fx, T["cta"] - 0.06, POP, -10)
msg_len = 34; ty0, ty1 = T["me"], END - 0.35
for k in range(msg_len): place(fx, ty0 + k * (ty1 - ty0) / msg_len, trim(KEY, 0.12, 0.02), -24)
place(fx, T["cta"] + 0.12, POP, -14); place(fx, T["comments"], POP, -13)

# ------------------------------------------------------------------ mix + master
music_d = music_f * duck[:, None]
g_music = (rms_db(voice[voice[:, 0] != 0]) - 9.0) - rms_db(music_d[int(1.5 * SR):int(20 * SR)])
music_d *= 10 ** (g_music / 20)
for name, x in (("music", music_d), ("fx", fx), ("voice", voice)):
    sf.write(f"build/stems/{name}.wav", x.astype(np.float32), SR)
mix = voice * 1.0 + music_d + fx * 0.9
mix = Pedalboard([Compressor(threshold_db=-16, ratio=2.5, attack_ms=8, release_ms=140)])(mix.T.astype(np.float32).copy(), SR).T
tmp = "build/stems/premaster.wav"; sf.write(tmp, mix.astype(np.float32), SR)
def lufs_of(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    summ = err.rsplit("Summary:", 1)[1]
    return float(summ.split("I:")[1].split("LUFS")[0]), float(summ.split("Peak:")[1].split("dBFS")[0])
lufs, _ = lufs_of(tmp)
# gain to target, then a true limiter (alimiter, no auto-level makeup) at -1.5 dB; one correction pass
gain = -14.0 - lufs
for _ in range(2):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.83:attack=4:release=60:level=disabled,"
                    f"afade=t=out:st={END - 0.25:.2f}:d=0.25,atrim=0:{END}", "-c:a", "pcm_s24le", "assets/mix.wav"], check=True)
    out_lufs, peak = lufs_of("assets/mix.wav")
    if abs(out_lufs + 14.0) < 0.3: break
    gain += -14.0 - out_lufs
print(f"music gain {g_music:+.1f} dB, premaster {lufs:.1f} LUFS -> mix {out_lufs:.1f} LUFS, true peak {peak:.1f} dBTP")
