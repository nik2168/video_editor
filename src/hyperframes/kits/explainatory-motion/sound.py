"""explainatory-motion sound engine: a synthesized 808 trap bed that drops down and boosts up at every reveal,
foley on every visual hit, the voice on top, mastered to -14 LUFS / -1.5 dBTP -> assets/mix.wav.

    .venv/bin/python src/hyperframes/kits/explainatory-motion/sound.py <project_dir>

Reads build/events.json (assemble.py), build/em.json (voice), optional build/sound.json:
    {"bpm": 137.14, "base": "full"|"calm", "intro": true, "boost_bars": 4, "music_db": -9, "fx_db": 0, "key": 0 (semitones), "boing": true}
Bed styles: intro (filtered hats + pad) · calm (kick, 808, clap, 8th hats, pad) · full (+ bell motif) · boost (16th hats, open hats, bells)
            · low (filtered kick + 808) · stop (pad only). Shorts default base "full", long-form (aspect h) "calm".
Stems go to build/stems/ for checking.
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from pedalboard import Pedalboard, Reverb, Compressor

P = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
KIT = Path(__file__).resolve().parent
SR = 48000
EVJ = json.loads((P / "build/events.json").read_text())
CFG = json.loads((P / "build/em.json").read_text())
SND = json.loads((P / "build/sound.json").read_text()) if (P / "build/sound.json").exists() else {}
EV, END = EVJ["events"], EVJ["end"]
LONG = EVJ["aspect"] == "h"
N = int((END + 0.3) * SR)
rng = np.random.default_rng(1234)
os.makedirs(P / "build/stems", exist_ok=True)
SFX = KIT / "sfx"

# ------------------------------------------------------------------ dsp helpers
def tt(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, order=4):
    f = np.atleast_1d(f)
    return sosfilt(butter(order, f if len(f) > 1 else f[0], btype=kind, fs=SR, output="sos"), x, axis=0)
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
def place(buf, t, x, db=0.0):
    if t is None or t >= END + 0.2: return
    x = st(x) * (10 ** (db / 20)); s = int(round(t * SR))
    if s < 0: x, s = x[-s:], 0
    n = min(len(x), len(buf) - s)
    if n > 0: buf[s:s + n] += x[:n]
def load(name):
    path = SFX / name
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def trim(x, d, fade=0.05):
    x = x[:int(d * SR)].copy(); f = int(fade * SR)
    if f and len(x) > f: x[-f:] *= np.linspace(1, 0, f)[:, None] if x.ndim == 2 else np.linspace(1, 0, f)
    return x
def reverb(x, room=0.6, wet=0.35, damp=0.5):
    return Pedalboard([Reverb(room_size=room, wet_level=wet, dry_level=1 - wet * 0.6, damping=damp, width=1.0)])(st(x).T.copy(), SR).T
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)
def mtof(m): return 440 * 2 ** ((m + SND.get("key", 0) - 69) / 12)

# ------------------------------------------------------------------ instruments: 808-style kit + tonal
def kick(v=1.0):
    t = tt(0.45); f = 48 + 110 * np.exp(-t / 0.028)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.26)
    click = hp(noise(0.006), 2500) * 0.5; body[:len(click)] += click
    return sat(body * v, 1.6)
def bass808(f, d, glide=None):
    t = tt(d); fr = f * (1 + 0.7 * np.exp(-t / 0.022))
    if glide: fr = fr * np.where(t > d * 0.55, (glide / f) ** np.clip((t - d * 0.55) / (d * 0.3), 0, 1), 1)
    x = sat(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.75), 2.4)
    r = int(0.03 * SR); x[-r:] *= np.linspace(1, 0, r); a = int(0.002 * SR); x[:a] *= np.linspace(0, 1, a)
    return x
def clap():
    x = np.zeros(int(0.4 * SR))
    for k, o in enumerate((0, 0.011, 0.023)):
        b = bp(noise(0.012), 900, 3200) * np.exp(-tt(0.012) / 0.004) * (0.8 + 0.2 * k); s = int(o * SR); x[s:s + len(b)] += b
    tail = bp(noise(0.35), 900, 3500) * np.exp(-tt(0.35) / 0.07) * 0.6
    x[int(0.03 * SR):int(0.03 * SR) + len(tail)] += tail[:len(x) - int(0.03 * SR)]
    return x * 1.6
HATF = [205.3, 304.4, 369.6, 522.7, 540.0, 800.0]
def hat(d=0.05, v=1.0):
    t = tt(max(d * 4, 0.06)); m = sum(np.sign(np.sin(2 * np.pi * f * 1.9 * t)) for f in HATF)
    return bp(m + noise(len(t) / SR) * 0.6, 7000, 14000) * np.exp(-t / d) * v * 0.5
def crash(d=1.6):
    t = tt(d)
    return hp(noise(d) * 0.7 + sum(np.sign(np.sin(2 * np.pi * f * 2.7 * t)) for f in HATF) * 0.05, 4500) * np.exp(-t / (d * 0.35))
def saw(f, t): return 2 * ((f * t) % 1.0) - 1
def pad(freqs, d):
    t = tt(d); x = np.zeros((len(t), 2))
    for f in freqs:
        for k, c in enumerate((-8, 0, 8)): x[:, k % 2] += saw(f * 2 ** (c / 1200), t + 0.13 * k)
    x = lp(x, 1100) * 0.08
    a, r = min(int(0.35 * SR), len(t) // 2), min(int(0.5 * SR), len(t) // 2)
    env = np.ones(len(t)); env[:a] = np.linspace(0, 1, a); env[len(t) - r:] *= np.linspace(1, 0, r)
    return x * env[:, None]
def bell(f, d=0.9):
    t = tt(d); idx = 2.4 * np.exp(-t / 0.18)
    return np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t / 0.32) * 0.5

# ------------------------------------------------------------------ fx instruments
def boom(d=2.6, f0=70, f1=27):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t / 0.35)
    x = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 1.0) * 1.2 + lp(noise(d), 500) * np.exp(-t / 0.18) * 0.9, 2.0)
    crack = bp(noise(0.08), 800, 5000) * np.exp(-tt(0.08) / 0.02) * 0.6; x[:len(crack)] += crack
    return reverb(x, 0.85, 0.25, 0.3)
def whip(d=0.16, lo=1800, hi=9000): return bp(noise(d), lo, hi) * np.hanning(int(d * SR)) ** 1.5
def whoosh(d=0.5, rise=True):
    t = tt(d); n = noise(d); lo, hi = bp(n, 300, 1400), bp(n, 1400, 7000); p = t / d if rise else 1 - t / d
    return (lo * (1 - p) + hi * p) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * 0.9
def tick(f=2600, d=0.03): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + hp(noise(d), 4000) * np.exp(-t / 0.002) * 0.3) * 0.7
def tock(f=1100, d=0.08): t = tt(d); return np.sin(2 * np.pi * f * t * (1 - 0.15 * t / d)) * np.exp(-t / 0.018) * 0.8
def thump(f=95, d=0.25):
    t = tt(d); fr = f * (1 + 0.8 * np.exp(-t / 0.02))
    return sat(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.07) + lp(noise(d), 1500) * np.exp(-t / 0.015) * 0.5, 1.5)
def riffle(d, rate=55):
    x = np.zeros(int(d * SR)); k = 0.0
    while k < d:
        c = bp(noise(0.004), 2000, 7000) * np.hanning(int(0.004 * SR)) * rng.uniform(0.4, 1.0); s = int(k * SR); x[s:s + len(c)] += c[:len(x) - s]
        k += rng.exponential(1 / rate)
    return x * np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 0.5
def tear(d=0.4):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * 260)):
        s = rng.integers(0, len(x) - 200); c = bp(noise(0.003), 1200, 6000) * rng.uniform(0.3, 1); x[s:s + len(c)] += c
    return x * np.linspace(1, 0.4, len(x))
def boing(f0=330, d=0.6):
    t = tt(d); f = f0 * (1 + 0.28 * np.sin(2 * np.pi * 16 * t) * np.exp(-t / 0.22)) * (1 - 0.15 * t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2) * 0.5
def laser(f0, f1, d): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.hanning(len(t)) * 0.35
def snip(): return np.concatenate([tick(5200, 0.025), np.zeros(int(0.05 * SR)), tick(4300, 0.03)]) * 1.2
def rev_cymbal(d=0.9): return crash(1.8)[::-1][-int(d * SR):]
def riser(d=1.5):
    t = tt(d); p = t / d
    return (bp(noise(d), 600, 9000) * p ** 2 * 0.7 + np.sin(2 * np.pi * np.cumsum(180 * 6 ** p) / SR) * p ** 2 * 0.25) * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(4 + 26 * p) / SR))
def tape_stop(x, s0, d):
    a, n = int(s0 * SR), int(d * SR)
    seg = x[a:a + int(d * 1.2 * SR)].copy()
    if len(seg) < 10: return x
    pos = np.cumsum(np.linspace(1, 0, n) ** 1.3)
    out = np.stack([np.interp(pos, np.arange(len(seg)), seg[:, c]) for c in range(2)], 1) * np.linspace(1, 0, n)[:, None] ** 0.5
    m = min(n, len(x) - a); x[a:a + m] = out[:m]
    return x

# ------------------------------------------------------------------ bed: style segments on a beat grid that re-anchors at every reveal
BPM = SND.get("bpm", 137.14); BEAT = 60 / BPM; STEP = BEAT / 4
PROGS = [([29, 29, 25, 27], [[53, 56, 60], [53, 56, 60], [49, 53, 56], [51, 55, 58]]),      # Fm Fm Db Eb
         ([29, 32, 27, 25], [[53, 56, 60], [56, 60, 63], [51, 55, 58], [49, 53, 56]]),      # Fm Ab Eb Db
         ([29, 25, 32, 31], [[53, 56, 60], [49, 53, 56], [56, 60, 63], [55, 58, 62]]),      # Fm Db Ab G-ish
         ([29, 27, 25, 24], [[53, 56, 60], [51, 55, 58], [49, 53, 56], [48, 52, 55]])]      # Fm Eb Db C
MOTIFS = [[[84, None, 80, None, 77, None, 79, 80], [84, None, 82, None, 80, None, 79, None], [85, None, 84, None, 80, None, 77, None], [87, None, 85, None, 84, None, 82, 79]],
          [[80, 84, None, 87, None, 84, 82, None], [80, None, 79, None, 80, None, 75, None], [77, 80, None, 84, None, 82, 80, None], [79, None, 82, None, 84, None, None, 79]],
          [[77, None, 77, 80, None, 84, None, 82], [80, None, 79, 77, None, 75, None, None], [77, None, 80, 84, None, 87, None, 85], [84, None, 82, 80, None, 79, None, None]],
          [[84, 82, 80, None, 79, None, 80, None], [77, None, None, 80, None, 82, None, None], [84, 82, 80, None, 85, None, 84, None], [82, None, 80, None, 79, None, 77, None]]]

drums = np.zeros((N, 2)); bass = np.zeros((N, 2)); hats = np.zeros((N, 2)); keys = np.zeros((N, 2))
def steps(anchor, a, b):
    k0 = int(np.ceil((a - anchor) / STEP - 1e-6)); k1 = int(np.floor((b - anchor) / STEP - 1e-6))
    return [(k, anchor + k * STEP) for k in range(k0, k1 + 1)]
def groove(anchor, a, b, style, prog):
    roots = [mtof(m) for m in PROGS[prog][0]]
    kicks = []
    for k, t0 in steps(anchor, a, b):
        bar, s = k // 16, k % 16; odd = bar % 2
        if style in ("calm", "full", "boost"):
            if s in ((0, 10) if not odd else (0, 3, 10, 14)): kicks.append((t0, bar))
            if s == 8: place(drums, t0, reverb(clap(), 0.4, 0.2), -4 if style != "calm" else -6)
            if (s % 2 == 0) or style == "boost" or (odd and s >= 12 and style != "calm"):
                place(hats, t0, hat(0.035, 1.0 if s % 4 == 0 else 0.6), -2 if style != "calm" else -5)
            if style == "boost" and s == 6: place(hats, t0, hat(0.22, 0.8), -6)
        elif style == "intro" and s % 2 == 0:
            place(hats, t0, hat(0.03, 0.8 if s % 4 == 0 else 0.5), -4)
        elif style == "low" and s in (0, 10):
            kicks.append((t0, bar))
    for i, (t0, bar) in enumerate(kicks):
        place(drums, t0, kick(), 0 if style != "calm" else -2)
        nxt = kicks[i + 1][0] if i + 1 < len(kicks) else min(b, t0 + BEAT * 4)
        glide = roots[(bar + 1) % 4] if (bar % 4 == 3 and nxt - t0 > BEAT) else None
        place(bass, t0, bass808(roots[bar % 4], max(0.12, min(nxt, b) - t0), glide), -3 if style not in ("low", "calm") else -6)
def harmony(anchor, a, b, style, prog):
    chords, motif = PROGS[prog][1], MOTIFS[prog]
    for k, t0 in steps(anchor, a, b):
        bar, s = k // 16, k % 16
        if s == 0:
            place(keys, t0, pad([mtof(m) for m in chords[bar % 4]], min(16 * STEP, b - t0) + 0.4), -2 if style not in ("intro", "stop", "low") else -5)
        if style in ("full", "boost") and s % 2 == 0 and motif[bar % 4][s // 2]:
            place(keys, t0, reverb(bell(mtof(motif[bar % 4][s // 2])), 0.7, 0.35), -13)

base = SND.get("base", "calm" if LONG else "full")
cuts = EVJ["cuts"]
reveals = [(e["from"], e["t"]) for e in EV if e["type"] == "reveal"]
forced = [(e["t"], e["style"]) for e in EV if e["type"] == "music"]
sec_starts = [t for _, t in EVJ["sections"]]
# style timeline: (start, style, anchor)
marks = [(0.0, "intro" if SND.get("intro", True) and len(cuts) > 1 else base)]
if marks[0][1] == "intro": marks.append((cuts[1], base))
for t, s in forced: marks.append((t, s))
boost_len = SND.get("boost_bars", 2 if not LONG else 4) * 16 * STEP
for a, r in reveals:
    marks.append((a, "drop")); marks.append((r, "boost"))
    if LONG or SND.get("boost_bars"): marks.append((r + boost_len, base))
marks.sort(key=lambda m: m[0])
anchors = [r for _, r in reveals] or [cuts[1] if len(cuts) > 1 else 0.0]
def anchor_at(t):
    past = [r for r in anchors if r <= t + 1e-6]
    return past[-1] if past else anchors[0]
def prog_at(t): return (sum(1 for s in sec_starts if s <= t + 1e-6) - 1) % len(PROGS)
segs = []
for i, (a, s) in enumerate(marks):
    b = marks[i + 1][0] if i + 1 < len(marks) else END - 0.35
    if b > a + 0.05: segs.append((a, b, s))
for a, b, s in segs:
    if s == "drop":
        harmony(anchor_at(a), a, b, "stop", prog_at(a))
        continue
    groove(anchor_at(a), a, b, s, prog_at(a)); harmony(anchor_at(a), a, b, s, prog_at(a))
beat_bus = drums + bass + hats
for a, b, s in segs:                                  # the beat falls off a cliff into each drop
    if s == "drop":
        beat_bus = tape_stop(beat_bus, a - 0.02, min(0.32, b - a))
        beat_bus[int((a - 0.02 + min(0.32, b - a)) * SR):int(b * SR)] = 0
music = beat_bus + keys
cutoff = np.full(N, 20000.0); tline = np.arange(N) / SR
for a, b, s in segs:
    m = (tline >= a) & (tline < b)
    if s in ("intro",): cutoff[m] = 1000
    if s in ("low", "stop", "drop"): cutoff[m] = 650
CUTS_HZ = [250, 600, 1500, 4000, 20000]
pos = np.interp(np.log(np.convolve(cutoff, np.ones(2400) / 2400, "same")), np.log(CUTS_HZ), np.arange(len(CUTS_HZ)))
music_f = np.zeros_like(music)
for i, c in enumerate(CUTS_HZ):
    music_f += (lp(music, c) if c < 20000 else music) * np.clip(1 - np.abs(pos - i), 0, 1)[:, None]

# ------------------------------------------------------------------ voice + ducking
vo, vsr = sf.read(str(P / CFG.get("voice", "assets/voice/vo.wav")), dtype="float32")
if vo.ndim > 1: vo = vo.mean(1)
if vsr != SR: raise SystemExit(f"voice must be {SR} Hz (got {vsr}); resample it first")
voice = np.zeros((N, 2)); n = min(len(vo), N); voice[:n] += st(vo[:n])
env = np.sqrt(np.convolve(vo ** 2, np.ones(int(0.03 * SR)) / int(0.03 * SR), "same")); env = env / (np.percentile(env, 95) + 1e-9)
e = np.zeros(N); e[:min(len(env), N)] = np.clip(env[:N], 0, 1)
sm = np.zeros(N); aa, ar = np.exp(-1 / (0.01 * SR)), np.exp(-1 / (0.18 * SR)); y = 0.0
for i in range(0, N, 32):
    x = e[i]; y = aa * y + (1 - aa) * x if x > y else ar * y + (1 - ar) * x; sm[i:i + 32] = y
duck = 1 - 0.55 * np.clip(sm, 0, 1)

# ------------------------------------------------------------------ foley: every event type has a sound
fx = np.zeros((N, 2))
WH, WHS, SW = load("whoosh.mp3"), load("whoosh-short.mp3"), load("swish.wav")
CK, CREAK, SONIC, IMP = load("cash-register.wav"), load("creaky-wooden-casket.wav"), load("sonic-boom-massive-sound.wav"), load("impact-bass-1.mp3")
FALL, SPARK, KEY, POP = load("fall.wav"), load("sparkle.mp3"), load("key-press.mp3"), load("pop-hi.wav")
FX_DB = SND.get("fx_db", 0)
def F(t, x, db): place(fx, t, x, db + FX_DB)
# real recorded foley (real-sfx skill over src/assets/sfx-library): its dry SFX track joins the fx stem, and the synth
# versions of the event types it voiced are muted so nothing doubles. sound.json: {"real_fx": "build/real/sfx.wav",
# "real_types": ["whoosh", "thump", ...], "real_db": 0}
REAL_TYPES = set(SND.get("real_types", [])) if SND.get("real_fx") else set()
for ev in EV:
    t, k = ev["t"], ev["type"]
    # realcues.py replaces only whip cuts; rush/dolly/drop/fly cuts keep their synth sound
    if (k in REAL_TYPES and k != "cut") or (k == "cut" and "cut" in REAL_TYPES and ev.get("kind", "").startswith("whip")): continue
    if k == "open": F(0.0, boom(2.2, 64, 28), -4); F(0.02, whoosh(0.55, rise=False), -16)
    elif k == "cut":
        kind = ev.get("kind", "")
        if kind.startswith("whip"): F(t - 0.12, trim(WH, 0.55), -8)
        elif kind in ("dolly-in", "rush-in"): F(t - 0.02, trim(WHS, 0.5), -10); F(t, thump(70, 0.4), -8)
        elif kind == "drop-in": F(t - 0.05, whoosh(0.3), -9)
        else: F(t - 0.1, whoosh(0.28), -10); F(t, thump(60, 0.4), -10)
    elif k == "whoosh": F(t, whoosh(ev.get("dur", 0.3)), -9)
    elif k == "whoosh_down": F(t, whoosh(0.9, rise=False), -10)
    elif k == "rise": F(t - 0.06, st(whip(0.18, 1500, 7000), rng.uniform(-0.3, 0.3)), -21)
    elif k == "drop": F(t + 0.12, st(tock(rng.uniform(900, 1500)), rng.uniform(-0.4, 0.4)), -24)
    elif k == "slam": F(t, boom(3.0, 75, 26), 0); F(t, trim(SONIC, 2.5, 0.8), -12); F(t, trim(IMP, 2.0), -6); F(t + 0.02, reverb(crash(1.6), 0.8, 0.3), -14)
    elif k == "count":
        n = ev.get("n", 16)
        for i in range(n): F(t + i * (ev["t1"] - t) / n, tick(1800 + 60 * i), -20)
    elif k == "land": F(t, thump(80, 0.4), -7)
    elif k == "pop": F(t - 0.03, POP, -14)
    elif k == "fly": F(t - 0.08, trim(WHS, 0.5), -12)
    elif k == "thump": F(t, thump(90, 0.3), -6)
    elif k == "riffle": F(t, st(riffle(ev.get("dur", 0.75), 120), -0.3), -6); F(t + 0.1, st(riffle(ev.get("dur", 0.75), 110), 0.3), -7)
    elif k == "sparkle": F(t, trim(SPARK, 1.2), -20)
    elif k == "swish": F(t - 0.05, trim(SW, 0.4), -10)
    elif k == "brick": F(t, thump(90 + 6 * ev.get("k", 0), 0.22), -8); F(t, riffle(0.05, 300), -16)
    elif k == "ladder":
        n = ev.get("n", 12)
        F(t - 0.2, whoosh(0.4, rise=False), -12)
        for i in range(n): F(t + i * (ev["t1"] - t) / n, tick(mtof(72 + 2 * i), 0.05), -15)
    elif k == "boom_small": F(t, boom(2.0, 80, 32), -4); F(t, trim(IMP, 2.0), -7)
    elif k == "flip": F(t, st(riffle(0.25, 200), 0.2), -8); F(t - 0.02, trim(SW, 0.4), -12)
    elif k == "scan":
        F(t, laser(700, 2600, ev["t1"] - t + 0.05), -14)
        for i in range(18): F(t + i * (ev["t1"] - t) / 18, tick(2400, 0.02), -24)
    elif k == "snip": F(t, snip(), -9)
    elif k == "tear": F(t, tear(0.42), -5); F(t + 0.25, trim(FALL, 1.2), -14)
    elif k == "sign": F(t - 0.05, trim(SW, 0.35), -8); F(t - 0.02, laser(900, 120, 0.32), -20)
    elif k == "sign_land": F(t, thump(110, 0.35), -3); F(t + 0.03, trim(CREAK, 1.2), -10)
    elif k == "rain": F(t + 0.05, st(riffle(1.6, 70), -0.4), -9); F(t + 0.3, st(riffle(1.5, 60), 0.4), -10)
    elif k == "phone_up": F(t - 0.08, whoosh(0.45, rise=True), -9)
    elif k == "ticks":
        tk, gap, mid = t, 0.13, ev.get("mid") or ev["t1"]
        while tk < ev["t1"]:
            F(tk, tick(2300, 0.025), -20 if tk < mid else -17); tk += gap; gap = max(0.035, gap * (0.93 if tk < mid else 0.97))
    elif k == "cash": F(t, CK, -4); F(t + 0.05, trim(SPARK, 1.4), -14)
    elif k == "phone_down": F(t, trim(FALL, 1.0), -12); F(t - 0.02, laser(700, 90, 0.35), -18)
    elif k == "boing" and SND.get("boing", True): F(t, boing(rng.uniform(260, 420)), -14)
    elif k == "cta": F(t - 0.6, rev_cymbal(0.6), -14); F(t, boom(1.8, 70, 30), -6); F(t - 0.06, POP, -10)
    elif k == "typing":
        n = max(1, ev.get("n", 20))
        for i in range(n): F(t + i * (ev["t1"] - t) / n, trim(KEY, 0.12, 0.02), -24)
    elif k == "card": F(t - 0.05, whoosh(0.35), -11); F(t + 0.25, thump(120, 0.2), -14)
    elif k == "marker": F(t, laser(1200, 1800, 0.25), -18)
    elif k == "rise_tone": F(t, laser(300, 900, 0.6), -14)
    # ---- diagram sets (drill / loop / earth)
    elif k == "drill":
        d = max(0.3, ev.get("t1", t + 1.5) - t); tm = tt(d)
        grind = sat(saw(55 + 6 * np.sin(2 * np.pi * 7 * tm), tm) * 0.5 + lp(noise(d), 260) * 1.4, 2.2) * np.sin(np.pi * np.clip(tm / d, 0, 1)) ** 0.3
        F(t, lp(grind, 900), -15); F(t, st(riffle(d, 40), 0.2), -20)
    elif k == "crack":
        for n in range(5): F(t + n * 0.06, st(bp(noise(0.05), 600, 4000) * np.exp(-tt(0.05) / 0.012), rng.uniform(-0.5, 0.5)), -8)
        F(t, thump(70, 0.3), -9)
    elif k == "flow":
        d = 1.6; tm = tt(d); F(t, st(bp(noise(d), 300, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.3 * tm)) * np.sin(np.pi * tm / d), -0.2), -19)
    elif k in ("hiss", "geyser"):
        d = 1.4 if k == "hiss" else 2.0; tm = tt(d); F(t, st(hp(noise(d), 3000) * np.exp(-tm / (d * 0.45)) * np.minimum(1, tm / 0.05), 0.15), -17 if k == "hiss" else -12)
        if k == "geyser": F(t, whoosh(0.8, rise=True), -10)
    elif k == "spinup":
        d = min(3.0, max(0.5, ev.get("t1", t + 2) - t)); tm = tt(d); f = 180 + 900 * (tm / d) ** 1.6
        F(t, st(np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 * np.minimum(1, tm / 0.4) * (1 - 0.6 * tm / d), 0.25), -18)
    elif k == "zap": F(t, boom(1.6, 90, 34), -6); F(t, st(hp(noise(0.25), 2500) * np.exp(-tt(0.25) / 0.05), 0), -10); F(t, trim(SPARK, 1.0), -14)
    elif k == "rise_long": d = min(3.0, max(0.4, ev.get("t1", t + 1) - t)); F(t, laser(220, 880, d), -20)
    elif k == "cool": d = min(3.0, max(0.4, ev.get("t1", t + 1) - t)); F(t, laser(900, 200, d), -20); F(t, st(bp(noise(d), 2000, 6000) * np.hanning(int(d * SR)) * 0.4, -0.3), -22)
    elif k == "reveal":
        a = ev["from"]
        d = max(0.6, min(1.6, t - a))
        F(t - d, riser(d), -12); F(t - min(0.85, d), rev_cymbal(min(0.85, d)), -10)
        F(t, boom(3.0, 72, 26), -1); F(t, trim(SONIC, 2.2, 0.8), -14)

if SND.get("real_fx"):
    rf = sf.read(str(P / SND["real_fx"]), dtype="float32", always_2d=True)
    if rf[1] != SR: raise SystemExit(f"real_fx must be {SR} Hz")
    place(fx, 0.0, rf[0][:, :2] if rf[0].shape[1] > 1 else np.repeat(rf[0], 2, 1), SND.get("real_db", 0.0))
# ------------------------------------------------------------------ mix + master
music_d = music_f * duck[:, None]
speech = voice[:, 0] != 0
g = (rms_db(voice[speech]) + SND.get("music_db", -9.0)) - rms_db(music_d[int(min(1.5, END / 4) * SR):int(END * 0.8 * SR)])
music_d *= 10 ** (g / 20)
# The voice is never compressed or limited together with the bed: one master compressor made every boom pull the
# voice down 3-6 dB (google-geothermal v1). The bed (music + fx) is ducked, low-cut under speech and compressed on
# its own, then given only the headroom the voice leaves under the limiter ceiling.
sp = np.clip(sm, 0, 1)[:, None]
fxd = fx * 0.9 * (1 - 0.37 * sp)                     # fx -4 dB under speech (the music already ducks)
bed = music_d + fxd
bed = bed - lp(bed, 150) * 0.6 * sp                  # ~-8 dB below 150 Hz while he talks: 808 and booms stop masking him
bed = Pedalboard([Compressor(threshold_db=-18, ratio=3, attack_ms=5, release_ms=120)])(bed.T.astype(np.float32).copy(), SR).T
for name, x in (("music", music_d), ("fx", fxd), ("voice", voice), ("bed", bed)):
    sf.write(str(P / f"build/stems/{name}.wav"), x.astype(np.float32), SR)
def lufs_of(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    summ = err.rsplit("Summary:", 1)[1]
    return float(summ.split("I:")[1].split("LUFS")[0]), float(summ.split("Peak:")[1].split("dBFS")[0])
tmp = P / "build/stems/premaster.wav"
sf.write(str(tmp), (voice + bed).astype(np.float32), SR)
gain = -14.0 - lufs_of(tmp)[0]
ceil = 0.8 / 10 ** (gain / 20)                       # the limiter ceiling, in premaster units
HOP = int(0.005 * SR); k = N // HOP
pk = lambda x: np.abs(x[:k * HOP]).max(1).reshape(k, HOP).max(1)
room = np.maximum(ceil - pk(voice), 0.08 * ceil)
gb = np.minimum(1.0, room / (pk(bed) + 1e-9))
for i in range(1, k): gb[i] = min(gb[i], gb[i - 1] + 0.004)   # instant attack, ~1 s release
for i in range(k - 2, -1, -1): gb[i] = min(gb[i], gb[i + 1] + 0.02)   # look-ahead: duck slightly before the hit
gbs = np.ones(N); gbs[:k * HOP] = np.repeat(gb, HOP)
bed *= gbs[:, None]
mix = voice + bed
sf.write(str(tmp), mix.astype(np.float32), SR)
lufs, _ = lufs_of(tmp)
gain = -14.0 - lufs
out = P / "assets/mix.wav"
for _ in range(3):   # alimiter with level=disabled: no auto makeup gain (pedalboard's Limiter adds some - don't use it here)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.83:attack=4:release=60:level=disabled,afade=t=out:st={END - 0.25:.2f}:d=0.25,atrim=0:{END}",
                    "-c:a", "pcm_s24le", str(out)], check=True)
    out_lufs, peak = lufs_of(out)
    if abs(out_lufs + 14.0) < 0.3: break
    gain += -14.0 - out_lufs
print(f"bed {base} @ {BPM} bpm, {len(reveals)} reveals, {len(segs)} segments; music {g:+.1f} dB; mix {out_lufs:.1f} LUFS, peak {peak:.1f} dBTP -> {out.relative_to(P)}")
