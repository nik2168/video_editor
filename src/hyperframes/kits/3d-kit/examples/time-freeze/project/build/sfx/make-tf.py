"""time-freeze sound, parts 1+2 (v3, 0-50.36 s). Real recordings only, no music, soft. Pattern: giant-light build/sfx/make-long.py.
Sources: src/assets/sfx-library + src/assets/sfx (owned), giant-light/assets/sfx-long (bsb 0608 street CC0, Tarpan tram CC BY 4.0),
stone-drop sfx-src (qubodup impacts CC0, birds+wind), assets/sfx-tf (Wikimedia Commons: Ferrari 250 GTO CC BY 4.0, Car Horn CC0,
Glass breaking Gravity Sound CC BY 4.0, church steps PD, cars PD).
STAND-INS (no recording owned/found, flagged in sfx-cues.json): tyre chirp = skipped; bird wing flaps = real whooshes pitched down;
dragonfly wings = Tarpan hum + pitched-down thin whooshes; heel steps = steps of 'church people walking' (PD, reverbed); "oof" skipped.
usage: .venv/bin/python src/hyperframes/videos/time-freeze/build/sfx/make-tf.py
out: output/time-freeze/stems/time-freeze-sfx.wav, time-freeze-mix.wav (vo + sfx), sfx-cues.json"""
import json, os, re, subprocess, tempfile
from pathlib import Path
import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parents[2]; REPO = ROOT.parents[3]
LIB = REPO / "src/assets/sfx-library"; SFX = REPO / "src/assets/sfx"; GL = REPO / "src/hyperframes/videos/giant-light/assets/sfx-long"
SD = REPO / "input/stone-drop/sfx-src"; TF = ROOT / "assets/sfx-tf"
OUT = REPO / "output/time-freeze/stems"
END = 50.36
SFX_GAIN = float(os.environ.get("SFXG", 7.0))


def load(path, ss=0.0, dur=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(dur)] if dur else []) + ["-i", str(path)]
    if af: cmd += ["-af", af]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def fade(a, fi=0.01, fo=0.05):
    a = a.copy(); n_ = len(a); i, o = min(int(fi * SR), n_), min(int(fo * SR), n_)
    if i: a[:i] *= np.linspace(0, 1, i)[:, None]
    if o: a[-o:] *= np.linspace(1, 0, o)[:, None]
    return a
def env(n_, pts):
    t = np.arange(n_) / SR; ts, ds = zip(*pts); return db(np.interp(t, ts, ds))[:, None]
def loop(a, n_, xf=0.25):
    x = min(int(xf * SR), len(a) // 3); out = np.zeros((n_, 2), np.float32); p = 0; w = np.sqrt(np.linspace(0, 1, x))[:, None]
    while p < n_:
        seg = a.copy(); seg[:x] *= w; seg[-x:] *= w[::-1]; m = min(len(seg), n_ - p); out[p:p + m] += seg[:m]; p += len(a) - x
    return out
def rate_play(a, rate_fn, dur):
    """play a at speed rate_fn(t_out) for dur seconds (pos wraps; a should be looped long enough first)"""
    t = np.arange(int(dur * SR)) / SR; pos = np.cumsum(rate_fn(t)); pos = pos[pos < len(a) - 1]
    i = pos.astype(int); f = (pos - i)[:, None]; return a[i] * (1 - f) + a[i + 1] * f
def slow(a, r, dur, xf=0.4):   # constant-speed playback (r<1 = slower and lower), looped as needed
    need = int(dur * SR * r) + SR; src = loop(a, need, xf) if len(a) < need else a
    return rate_play(src, lambda t: np.full_like(t, r), dur)
def pitch(a, st): return rate_play(a, lambda t: np.full_like(t, 2 ** (st / 12)), len(a) / SR / 2 ** (st / 12))
def pan(a, l0, l1):   # equal-power pan from l0 to l1 (0 = L, 1 = R) across the buffer
    p = np.linspace(l0, l1, len(a)); return a * np.stack([np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)], 1) * np.sqrt(2)
def mono_fx(a, fx):   # run a stereo buffer through an ffmpeg filter chain
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", fx, "-f", "f32le", "-"],
                       input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()

track = np.zeros((int(END * SR) + SR, 2), np.float32); intro = np.zeros((4 * SR, 2), np.float32)
log = []
def put(a, t, g=0.0, label="", buf=None):
    buf = track if buf is None else buf; i = int(round(t * SR))
    if i < 0: a = a[-i:]; i = 0
    a = np.nan_to_num(a); m = min(len(a), len(buf) - i)
    if m > 0: buf[i:i + m] += a[:m] * db(g)
    log.append({"t": round(t, 3), "cue": label, "gain_db": g})
def bed(a, t0, t1, g, label, fi=0.3, fo=0.3, xf=0.3, buf=None):
    n_ = int((t1 - t0) * SR); seg = loop(a, n_, xf)
    put(seg * env(n_, [(0, -60), (fi, 0), (max(t1 - t0 - fo, fi), 0), (t1 - t0, -60)]), t0, g, label, buf)

# ---- sources
STREET = load(GL / "bsb-0608-street-and-roads.mp3", ss=3, dur=40, af="highpass=f=60")                 # BigSoundBank 0608, CC0
STREET_SLOW = load(GL / "bsb-0608-street-and-roads.mp3", ss=3, dur=40, af="highpass=f=60,lowpass=f=6000")  # lowpass pre-varispeed: 6 kHz x 0.4 = 2.4 kHz
STREET_SLOW2 = load(GL / "bsb-0608-street-and-roads.mp3", ss=3, dur=40, af="highpass=f=60,lowpass=f=12000")  # x0.2 = 2.4 kHz
HUM = load(GL / "WWS_FSRTarpan233vancarinterior.ogg", af="lowpass=f=800")                         # CC BY 4.0
BIRDW = load(SD / "Birds_and_Wind_-_Ambient_1.ogg", ss=5, dur=20, af="highpass=f=150,lowpass=f=3500")
FERR = load(TF / "ferrari-250gto.ogg", ss=19.5, dur=3)                                              # V12, CC BY 4.0
HORN = load(TF / "car-horn.wav", dur=0.4)                                                          # CC0
GLASS1 = load(TF / "glass1.wav"); GLASS3 = load(TF / "glass3.wav")                                  # Gravity Sound, CC BY 4.0
CARS = load(TF / "cars-bridge.ogg", ss=5, dur=60, af="highpass=f=80")                              # PD
CARS_SLOW = load(TF / "cars-bridge.ogg", ss=5, dur=60, af="highpass=f=80,lowpass=f=6000")
STEPS = load(TF / "church-steps.ogg", ss=10.3, dur=2.8, af="highpass=f=200")                        # PD, ~5 steps at 0.5 s
STEP_A = load(TF / "church-steps.ogg", ss=16.2, dur=0.35, af="highpass=f=200,lowpass=f=2500")       # single steps for scuffs
STEP_B = load(TF / "church-steps.ogg", ss=14.0, dur=0.35, af="highpass=f=200,lowpass=f=2500")
METAL = load(SD / "impact/qubodupImpact/qubodupImpactMetal.ogg")                                    # CC0
FLESH1 = load(SD / "impact/qubodupImpact/qubodupImpactMeat01.ogg"); FLESH2 = load(SD / "impact/qubodupImpact/qubodupImpactMeat02.ogg")
def lib(p, af=None): return load(LIB / p, af=af)
WH_LONG, WH_SOFT, WH_THIN = lib("whoosh/7941e04f.mp3"), lib("whoosh/b7ae7822.mp3"), lib("whoosh/f1dc6045.mp3")
TH_DEEP, TH_HEAVY, TH_SOFT = lib("thump/47aa1d50.mp3"), lib("thump/ac6f066e.mp3"), lib("thump/cf6310c4.mp3")
CRACK = lib("crack/08be52cb.mp3")
SUB = load(SFX / "sub-hit.wav"); AIR = load(SFX / "air-swell.wav", af="highpass=f=1500"); SWISH = load(SFX / "swish-soft.wav", af="lowpass=f=4000"); GTICK = load(SFX / "glass-tick.wav")

# =========== 0 - 1.54: the crash (built in a side buffer, pitched down 1.36-1.54, hard cut at 1.54)
bed(STREET, 0, 1.9, -9, "city street ambience: traffic + distant voices (BigSoundBank 0608, CC0)", fi=0.05, fo=0.05, buf=intro)
rev = rate_play(loop(FERR, 4 * SR, 0.1), lambda t: 0.85 + 0.45 * np.clip(t / 0.83, 0, 1), 0.83)
put(fade(rev, 0.05, 0.05), 0, -4, "Ferrari V12 rev rising (250 GTO engine, CC BY 4.0); tyre chirp: no recording, skipped", intro)
put(fade(HORN[:int(0.18 * SR)], 0.005, 0.04), 0.45, -10, "Figo horn blip (Car Horn, CC0)", intro)
put(fade(METAL, 0.001, 0.6) , 0.83, -3, "IMPACT: heavy metal crunch (qubodup metal, CC0)", intro)
put(fade(pitch(TH_HEAVY, -4), 0.001, 0.5), 0.83, -4, "IMPACT: body thump", intro)
put(fade(GLASS1, 0.001, 0.4), 0.83, -4, "IMPACT: glass shatter (Gravity Sound, CC BY 4.0)", intro)
put(fade(pitch(CRACK, 4), 0.001, 0.2), 0.86, -8, "IMPACT: plastic debris (crack)", intro)
put(fade(pitch(METAL, -5), 0.01, 0.5), 0.95, -8, "metal scrape (qubodup metal, -5 st)", intro)
put(fade(GLASS3[int(0.4 * SR):], 0.01, 0.3), 1.0, -12, "glass tinkle (tail of Glass breaking 3)", intro)
put(fade(GTICK, 0.002, 0.2), 1.2, -18, "glass tinkle (single soft tick)", intro)
# 1.36 -> 1.54: varispeed down to 0.3 over 0.18 s, then hard cut
i0 = int(1.36 * SR); head = intro[:i0]
tail = rate_play(intro[i0:], lambda t: 1 - 0.7 * np.clip(t / 0.18, 0, 1), 0.18)
put(head, 0, 0, "crash pre-cut", track); put(fade(tail, 0, 0.02), 1.36, 0, "pitch-down to 0.3x, then HARD CUT at 1.54", track)

# =========== v3 story times come from assets/voice/lines.json (real picture times from the shots peer)
LN = json.loads((ROOT / "assets/voice/lines.json").read_text())
S = {k: LN[k]["start"] for k in LN}; E_ = {k: LN[k]["end"] for k in LN}
T_GRAB = S["n5"] + 0.58 * (E_["n5"] - S["n5"]); T_SAFE = T_GRAB + 2.1       # shove slow-mo 2.1 s, then world ramps to 1x over 0.45 s
T_WALK = S["n4"] + 0.2                                                      # she stands still until here, hesitant start, normal pace after 1.3 s
T_SLOW1 = S["n6"] + 0.4; T_SLOW2 = S["n7"] + 1.3; T_DF = S["n8"] + 1.6; T_BACK1 = S["n9"] + 0.5   # 0.6x, 0.28x, 0.12x, back to 1x
T_SLAP = S["n10"] + 0.62 * (E_["n10"] - S["n10"])

# frozen world: low whoomp, then only her steps
put(fade(pitch(TH_DEEP, -10), 0.002, 1.0), 1.54, -6, "soft low whoomp (thump deep, -10 st)")
put(fade(SUB, 0.002, 0.8), 1.54, -12, "sub thump")
bed(AIR, 1.9, T_GRAB, -40, "very faint high air / room tone", fi=1.5, fo=0.8, xf=0.5)
d = T_GRAB - T_WALK
st = mono_fx(rate_play(loop(STEPS, 12 * SR, 0.1), lambda t: 0.75 + 0.55 * np.clip(t / 1.3, 0, 1), d), "aecho=0.8:0.4:60|110:0.25|0.12")
put(fade(st * env(len(st), [(0, -8), (1.3, 0)]), 0.01, 0.1), T_WALK, -1, "her heels: hesitant start, normal pace after 1.3 s (church steps PD, slight reverb)")

# n5: the grab and slow-mo shove (girl 0.45x, world nearly still), world ramps to 1x, Ferrari slides past
put(fade(mono_fx(SWISH, "lowpass=f=3000"), 0.01, 0.3), T_GRAB - 0.08, -13, "cloth rustle / grab")
put(fade(slow(WH_LONG, 0.4, 2.3), 0.15, 0.4), T_GRAB, -11, "soft slowed whoosh: the shove (long whoosh 0.4x)")
sl = mono_fx(rate_play(loop(STEPS, 8 * SR, 0.1), lambda t: np.full_like(t, 0.45), 2.1), "lowpass=f=2200,aecho=0.8:0.4:90|170:0.25|0.12")
put(fade(sl, 0.05, 0.2), T_GRAB, -4, "her slowed footsteps (church steps 0.45x)")
put(fade(WH_LONG, 0.02, 0.5), T_SAFE + 0.1, -8, "whoosh: Ferrari slides past")
fe = rate_play(loop(FERR, 4 * SR, 0.1), lambda t: 1.0 - 0.25 * np.clip(t / 2.0, 0, 1), 2.2)
put(pan(fade(fe, 0.1, 0.8), 0.0, 1.0), T_SAFE + 0.1, -9, "Ferrari V12 passes, sliding, pan L to R (250 GTO CC BY 4.0)")
put(pan(fade(CARS[int(14 * SR):int(18 * SR)], 0.2, 0.8), 0.1, 0.95), T_SAFE + 0.3, -10, "car pass (cars over bridge PD)")

# city ambience follows the world speed: 0.12x (shove) -> 1x -> 0.6x (bird) -> 0.28x -> 0.12x (dragonfly) -> 1x (n9) -> 0.3x (hand) -> slap
P = [(T_GRAB, .12), (T_SAFE, .12), (T_SAFE + .45, 1), (T_SLOW1, 1), (T_SLOW1 + .6, .6), (T_SLOW2 - .1, .6), (T_SLOW2 + .3, .28),
     (T_DF, .28), (T_DF + .4, .12), (T_BACK1, .12), (T_BACK1 + .4, 1), (S["n10"], 1), (S["n10"] + .4, .3), (T_SLAP, .3)]
tt, rr = zip(*P); n_ = int((T_SLAP - T_GRAB) * SR); t = np.arange(n_) / SR + T_GRAB; rate = np.interp(t, tt, rr)
amb = rate_play(loop(STREET_SLOW, int(70 * SR), 0.3), lambda x: rate[np.minimum((x * SR).astype(int), n_ - 1)], T_SLAP - T_GRAB)
amb = amb * db(-14 + 14 * (np.interp(np.arange(len(amb)) / SR + T_GRAB, tt, rr)[:, None] - 0.12) / 0.88)
put(fade(amb, 0.1, 0.15), T_GRAB, -10, "city ambience follows world speed (varispeed 0.12x/1x/0.6x/0.28x/0.12x/1x/0.3x)")

# n6: bird flies low (world 1x -> 0.6x at n6.s+0.4); n7+1.3: world drops to 0.28x
t, k = S["n6"] + 0.2, 0
while t < T_SLOW2:
    sp = 0.6 if t > T_SLOW1 + 0.6 else 1.0; close = S["n6"] + 1.0 <= t <= S["n6"] + 4.2
    put(fade(pitch(WH_SOFT if k % 2 else WH_LONG, -9 if sp == 1 else -14)[:int(0.8 * SR)], 0.05, 0.3), t, -10 if close else -19,
        "bird wing flap (whoosh pitched; stand-in) " + ("close" if close else "far"))
    t += 0.45 / sp; k += 1
put(pan(fade(WH_SOFT, 0.05, 0.6), 0.0, 1.0), S["n6"] + 1.6, -8, "bird passes low over the road: soft whoosh L to R")
put(fade(pitch(TH_DEEP, -10), 0.002, 1.2), T_SLOW2, -12, "soft low drop: world to 0.28x")
put(fade(pitch(TH_SOFT, -12), 0.002, 0.8), T_SLOW1, -20, "soft low sink: world to 0.6x")

# n8: dragonfly darts around (soft, low), then 0.12x; n9: world back to 1x, fly goes to the boy's cheek
bed(pitch(HUM, -3), S["n8"] - 0.2, T_DF, -32, "dragonfly flight: soft low hum", fi=0.4, fo=0.3)
rng = np.random.default_rng(7)
for t in np.arange(S["n8"] + 0.1, T_DF - 0.2, 0.95):
    a, b = rng.uniform(0.1, 0.9, 2)
    put(pan(fade(pitch(WH_THIN, -12)[:int(0.55 * SR)], 0.04, 0.3), a, b), t, -27, "dragonfly dart (thin whoosh -12 st, panned; stand-in)")
bed(pitch(HUM, -10), T_DF, T_BACK1 + 0.3, -42, "dragonfly at 0.12x: almost nothing", fi=0.4, fo=0.3)
T_LAND = T_BACK1 + 1.5
bed(pitch(HUM, -3), T_BACK1 + 0.1, T_LAND, -26, "dragonfly flies to the boy's cheek (hum)", fi=0.15, fo=0.1)
for t in (T_BACK1 + 0.3, T_BACK1 + 0.8): put(pan(fade(pitch(WH_THIN, -10)[:int(0.5 * SR)], 0.03, 0.25), 0.3, 0.7), t, -26, "dragonfly flutter")

# n10: slow-mo hand, SLAP at n10 + 62%, stunned silence
dh = T_SLAP - S["n10"]
put(fade(slow(WH_LONG, 0.3, dh) * env(int(dh * SR), [(0, -22), (dh, 0)]), 0.1, 0.02), S["n10"], -9, "long slowed whoosh building (hand approaches, slow-mo)")
put(fade(pitch(WH_THIN, -15)[:int(0.35 * SR)], 0.02, 0.2), T_SLAP - 0.25, -22, "dragonfly lifts off")
put(fade(FLESH1, 0.0005, 0.25), T_SLAP, 3, "SLAP (qubodup flesh impact, CC0), crisp")
put(fade(FLESH2, 0.0005, 0.2), T_SLAP + 0.002, -3, "SLAP layer 2")
T_PARK = T_SLAP + 0.7
bed(BIRDW, T_PARK, END, -8, "park ambience returns: birds far off + wind (stone-drop Birds_and_Wind)", fi=0.6, fo=1.2, xf=0.5)
bed(CARS[int(2 * SR):int(20 * SR)], T_PARK, END, -20, "distant traffic (cars over bridge PD)", fi=0.6, fo=1.2, xf=0.5)
put(fade(STEP_A, 0.005, 0.1), T_PARK + 1.0, -18, "her shoes shifting")
track = track[:int(END * SR)]
dip = np.ones(len(track)); i0, i1, i2 = int((T_SLAP + 0.09) * SR), int((T_SLAP + 0.42) * SR), int((T_SLAP + 1.1) * SR)
dip[i0:i1] = 0.03; dip[i1:i2] = np.linspace(0.03, 1, i2 - i1)
slap_tail = track[int(T_SLAP * SR):i0].copy()
track = track * dip[:, None]; track[int(T_SLAP * SR):i0] = slap_tail
track = mono_fx(track, "alimiter=limit=0.7:level=false:attack=1:release=60")
log.append({"t": round(T_SLAP + 0.09, 2), "cue": "stunned silence (everything dips ~0.35 s), park ambience returns", "gain_db": 0})

# ---- narrator + ducking (same logic as make-long)
vo = load(ROOT / "assets/voice/vo.wav")
voice = np.zeros_like(track); voice[:len(vo)] = vo[:len(track)]
lev = np.sqrt(np.convolve(voice.mean(1) ** 2, np.ones(1440) / 1440, "same"))
act = np.clip((20 * np.log10(lev + 1e-6) + 45) / 15, 0, 1)
dk = np.zeros_like(act); a_, r_ = 1 - np.exp(-1 / (0.03 * SR)), 1 - np.exp(-1 / (0.35 * SR))
for i in range(1, len(act)): dk[i] = dk[i - 1] + ((a_ if act[i] > dk[i - 1] else r_) * (act[i] - dk[i - 1]))
keep = np.zeros(len(track))
for s in (0.83, 1.54, T_SAFE + 0.1, T_SLAP): keep[int((s - 0.05) * SR):int((s + 0.8) * SR)] = 1
sfx = track * db(SFX_GAIN - 3 * dk * (1 - keep))[:, None]

OUT.mkdir(parents=True, exist_ok=True); tmp = Path(tempfile.mkdtemp())
def write(a, p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(p)], input=a.astype(np.float32).tobytes(), check=True)
write(mono_fx(sfx, "alimiter=limit=0.89:level=false"), OUT / "time-freeze-sfx.wav")
mix = voice + sfx; write(mix, tmp / "mix-raw.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp / "mix-raw.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
gain = -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "mix-raw.wav"), "-af", f"volume={gain}dB,alimiter=limit=0.82:level=false", "-c:a", "pcm_s24le", str(OUT / "time-freeze-mix.wav")], check=True)
on = dk > 0.8; vr = 20 * np.log10(np.sqrt(np.mean(voice[on] ** 2)) + 1e-9); sr_ = 20 * np.log10(np.sqrt(np.mean(sfx[on] ** 2)) + 1e-9)
print(f"master gain {gain:.1f} dB; sfx {vr - sr_:.1f} dB under the voice while speaking; {len(log)} cues")
(OUT / "sfx-cues.json").write_text(json.dumps(sorted(log, key=lambda c: c["t"]), indent=1))
