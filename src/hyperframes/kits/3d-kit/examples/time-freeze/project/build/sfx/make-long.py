"""giant-light LONG sound (copy of build/sfx/make.py for the 16:9 version). Every time is read, none is hard-coded:
B = line starts parsed from assets/beats-long.js, E = last-word end of each line from assets/voice-long/ends.json,
END = B.end. Real recordings only: src/assets/sfx-library, car-lightning tesla spark, stone-drop wind.
Ducked under the narrator, mastered to -14 LUFS.
usage: .venv/bin/python build/sfx/make-long.py
out: output/giant-light/long/stems/giant-light-long-sfx.wav, giant-light-long-mix.wav (voice + sfx), sfx-cues-long.json"""
import json, re, subprocess, tempfile
from pathlib import Path
import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parents[2]; REPO = ROOT.parents[3]
SRC = REPO / "input/stone-drop/sfx-src"; CL = REPO / "backup/compilation-2/input/car-lightning/sfx-src"; LIB = REPO / "src/assets/sfx-library"
OUT = REPO / "output/giant-light/long/stems"
SFX_GAIN = 7.0      # base SFX level before ducking (tuned so the SFX sit about 10 dB under the narrator while speaking)

# ---- timing: every time below comes from these two files
bm = re.search(r"export const B = \{(.*?)\};", (ROOT / "assets/beats-long.js").read_text(), re.S)
Bd = {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", bm.group(1))}
Ed = json.loads((ROOT / "assets/voice-long/ends.json").read_text())
END = Bd["end"]
def n(k): return Bd[f"n{k}"]     # line start
def e(k): return Ed[f"n{k}"]     # line end (last word)


def load(path, ss=0.0, dur=None, af=None):
    """decode a source to stereo float32 @48k; ss/dur in seconds; af = extra ffmpeg filter chain"""
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(dur)] if dur else []) + ["-i", str(path)]
    if af: cmd += ["-af", af]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def db(x): return 10 ** (x / 20)
def env(n_, pts):   # piecewise-linear gain in dB over a buffer: pts = [(t, dB), ...] seconds from the buffer start -> linear gain
    t = np.arange(n_) / SR; ts, ds = zip(*pts); return db(np.interp(t, ts, ds))[:, None]
def fade(a, fi=0.01, fo=0.05):
    a = a.copy(); n_ = len(a); i, o = min(int(fi * SR), n_), min(int(fo * SR), n_)  # fades never longer than the clip
    if i: a[:i] *= np.linspace(0, 1, i)[:, None]
    if o: a[-o:] *= np.linspace(1, 0, o)[:, None]
    return a
def varispeed(a, rate):   # rate(t_out) -> playback speed; real recordings re-speeded (lower = slower and longer)
    n_out = int(len(a) / 0.3); t = np.arange(n_out) / SR; pos = np.cumsum(rate(t)); pos = pos[pos < len(a) - 1]
    i = pos.astype(int); f = (pos - i)[:, None]; return a[i] * (1 - f) + a[i + 1] * f
def loop(a, n_, xf=0.25):   # loop a recording to n_ samples with an equal-power crossfade at every seam
    x = int(xf * SR); out = np.zeros((n_, 2), np.float32); p = 0; w = np.sqrt(np.linspace(0, 1, x))[:, None]
    while p < n_:
        seg = a.copy(); seg[:x] *= w; seg[-x:] *= w[::-1]; m = min(len(seg), n_ - p); out[p:p + m] += seg[:m]; p += len(a) - x
    return out
def pitch(a, st): return varispeed(a, lambda t: np.full_like(t, 2 ** (st / 12)))


track = np.zeros((int(END * SR) + SR, 2), np.float32)
log = []
def put(a, t, g=0.0, label=""):
    i = int(t * SR)
    if i < 0: a = a[-i:]; i = 0
    if not np.isfinite(a).all(): print("NaN in", label); a = np.nan_to_num(a)
    m = min(len(a), len(track) - i)
    if m > 0: track[i:i + m] += a[:m] * db(g)
    log.append({"t": round(t, 3), "cue": label, "gain_db": g})

def lib(p, af=None): return load(LIB / p, af=af)
def hit(a, t, g, label, fi=0.002, fo=0.3): put(fade(a, fi, fo), t, g, label)
def sweep(a, t0, t1, g, label, fi=0.3, fo=0.3, rev=False, xf=0.2):
    """a recording (looped if short) filling [t0, t1] with fades; rev = played backwards"""
    n_ = int((t1 - t0) * SR); seg = loop(a[::-1].copy() if rev else a, n_, xf)
    seg = seg * env(n_, [(0, -60), (fi, 0), (max(t1 - t0 - fo, fi), 0), (t1 - t0, -60)])
    put(seg, t0, g, label)
def ticks(a, t0, t1, step, g, label):
    t = t0
    while t < t1: put(fade(a, 0.001, 0.03), t, g, label); t += step


# ---- sources (each file: one role; real recordings only)
TESLA = load(CL / "tesla-spark.wav")
WATER = lib("water/9d0ed2d4.mp3")
WIND = load(SRC / "Birds_and_Wind_-_Ambient_1.ogg", ss=5, dur=20, af="highpass=f=150,lowpass=f=3500")
RUM = pitch(lib("riser/96a9062b.mp3"), -24)           # the Short's space bed
DEEP = pitch(lib("riser/96a9062b.mp3"), -36)          # space bed pitched further down: underwater-ish
RISE = lib("riser/dd07153a.mp3")
WHOOSH_LONG = lib("whoosh/7941e04f.mp3")
WHOOSH_SOFT = lib("whoosh/b7ae7822.mp3")
WHOOSH_FAST = lib("whoosh/1fbddd97.mp3")
WHOOSH_THIN = lib("whoosh/f1dc6045.mp3")
WHOOSH_STRIKE = lib("whoosh/2068f6d9.mp3")
THUMP_DEEP = lib("thump/47aa1d50.mp3")
THUMP_SOFT = lib("thump/cf6310c4.mp3")
THUMP_HEAVY = lib("thump/ac6f066e.mp3")
THUMP_TWITCH = lib("thump/d7cb42d3.mp3")
POP = lib("pop/0f2793da.mp3"); POP2 = lib("pop/86a83b0f.mp3"); POP3 = lib("pop/8a497b13.mp3"); POP4 = lib("pop/57fc1a1b.mp3")
POP5 = lib("pop/6648e388.mp3"); POP6 = lib("pop/130a70f2.mp3"); POP7 = lib("pop/9cd6c9fc.mp3")
HIT_BIG = lib("hit/f29163f7.mp3"); HIT_MID = lib("hit/117fb482.mp3"); HIT_WARM = lib("hit/210a2965.mp3")
METAL = lib("crack/08be52cb.mp3")                     # metallic-ish crack for the second boot shove (not verified by ear)
CLICK = lib("click/c282a8c6.mp3"); CLICK2 = lib("click/ea9dc47e.mp3")
STEAM = pitch(lib("steam/d25c1633.mp3"), 5)
ZAP = lib("zap/0949f756.mp3")


def ambient(t0, t1, water=True, wg=-16, wig=-20):
    if water: sweep(WATER, t0, t1, wg, "harbour water", fi=0.6, fo=0.8, xf=0.4)
    sweep(WIND, t0, t1, wig, "wind", fi=0.6, fo=0.8, xf=0.5)

# ---- beds
sweep(RUM, 0, n(3) - 1.3, -30, "space low bed", fi=2.5, fo=1.3, xf=0.5)                          # from 0, fade out to the street
sweep(DEEP, n(36), n(38), -28, "underwater-ish bed", fi=0.8, fo=0.8, xf=0.5)
sweep(WIND, n(38), n(39), -20, "wind", fi=0.3, fo=0.3, xf=0.5)
sweep(RUM, n(39), n(43), -30, "space bed", fi=0.8, fo=1.0, xf=0.5)
sweep(WIND, n(43), n(44), -20, "wind", fi=0.3, fo=0.3, xf=0.5)
sweep(RUM, n(44), n(45) + 1.5, -30, "space bed", fi=0.8, fo=1.2, xf=0.5)
ambient(END - 2.0, END, water=True, wg=-16, wig=-20)                                                 # harbour for the last 2 s

# ---- the step down and the street
hit(pitch(THUMP_DEEP, -10), n(3) - 0.15, -6, "deep thump")
hit(pitch(WHOOSH_LONG, -9), n(3) - 1.3, -11, "long falling whoosh, zoom to the street", 0.1, 0.8)
# boot shoves two cars: thump + hit, then a second thump + hit with a metallic crack

# ---- space station, Earth to Moon, Sun
for dt in (6.0, 7.9, 9.8):
    hit(POP4, n(15) + dt, -13, "light Earth to Moon: pop", 0.001, 0.08)
    hit(CLICK, n(15) + dt, -15, "light Earth to Moon: click", 0.001, 0.05)
sweep(pitch(RISE, -12), n(16) + 1.0, e(16) + 1.6, -11, "riser pitched down to the Sun settling", fi=0.3, fo=0.2)
hit(pitch(HIT_MID, -5), e(16) + 1.6, -6, "the Sun settles on her shoulder: low hit", 0.002, 0.8)

# ---- km counter, speed, dial
ticks(CLICK, n(17) + 2.6, n(18) - 1.2, 0.2, -18, "km counter tick")
hit(pitch(WHOOSH_FAST, 2), n(19) + 0.8, -9, "see-through arm sweeps up", 0.005, 0.2)
hit(pitch(HIT_MID, 2), n(19) + 1.9, -10, "dial hit", 0.001, 0.2)
hit(pitch(WHOOSH_STRIKE, 3), n(20) + 0.4, -12, "crossed out: whoosh 1", 0.005, 0.1)
hit(pitch(WHOOSH_STRIKE, 1), n(20) + 0.65, -12, "crossed out: whoosh 2", 0.005, 0.1)
# energy line graph (replaced the white bar 11-18): same sounds as the elephant chart card. Card fades in n20+1.9, curve draws n20+2.6 -> n21-1.6, card out n21-0.95
hit(pitch(WHOOSH_SOFT, 3), n(20) + 1.85, -17, "energy chart slides in: soft whoosh", 0.01, 0.4)
_e0, _e1 = n(20) + 2.6, n(21) - 1.6
for i, f in enumerate([0.45, 0.7, 0.9]): hit(pitch(lib("pop/" + sorted(p.name for p in (LIB / "pop").iterdir())[0], af="lowpass=f=2500"), 2 + 2 * i), _e0 + f * (_e1 - _e0), -21, f"energy curve tick {i + 1}: soft pop", 0.002, 0.2)
hit(pitch(WHOOSH_SOFT, -3), n(21) - 0.95, -19, "energy chart out: soft whoosh", 0.01, 0.4)
sweep(pitch(RISE, -14), n(21) + 0.8, n(21) + 1.8, -13, "soft riser: bones light up", fi=0.2, fo=0.5)

# ---- the pull crawling down the bone, the hand twitch
sweep(pitch(TESLA, -10), n(23), e(24) + 1.9, -24, "spark crackle, slowed, rising", fi=1.0, fo=0.5, xf=0.1)
hit(POP6, e(24) + 1.9, -10, "hand twitches: pop", 0.001, 0.08)
hit(THUMP_TWITCH, e(24) + 1.9, -12, "hand twitches: thump", 0.002, 0.25)

# ---- light leaves the Sun, the old arm, brain
hit(STEAM, n(26) + 0.6, -14, "light leaves the Sun: steam hiss up", 0.05, 0.4)
ticks(CLICK, n(26) + 0.6, n(27) - 0.6, 0.22, -20, "tick to the light")
hit(POP, n(27) - 0.6, -10, "light arrives: pop", 0.001, 0.06)
hit(pitch(WHOOSH_SOFT, 0), n(27) + 0.6, -15, "the old arm appears: soft whoosh", 0.1, 0.5)
hit(POP2, n(27) + 2.2, -12, "old arm: pop", 0.001, 0.06)
sweep(pitch(RISE, -5), n(28) + 0.3, n(28) + 1.3, -13, "soft riser: brain", fi=0.2, fo=0.3)
sweep(pitch(TESLA, -7), n(30) + 0.8, n(31) - 0.4, -18, "touch travels to the brain: crackle", fi=0.3, fo=0.3, xf=0.1)
hit(POP5, n(31) - 0.4, -11, "touch reaches the brain: pop", 0.001, 0.08)
sweep(pitch(TESLA, -7), n(31) + 2.2, n(32) - 1.0, -18, "order travels back: crackle", fi=0.3, fo=0.3, xf=0.1)
hit(POP5, n(32) - 1.0, -11, "order back: pop", 0.001, 0.08)

# ---- heartbeat, years counter, Suns filling in, collapse
t = n(32) + 0.5
while t < n(34):
    hit(pitch(THUMP_SOFT, -4), t, -16, "heartbeat lub", 0.002, 0.15)
    hit(pitch(THUMP_SOFT, -4), t + 0.12, -18, "heartbeat dub", 0.002, 0.15)
    t += 0.9
ticks(CLICK2, n(33) + 1.5, n(34) - 1.0, 0.25, -20, "years counter tick")
t, t_end = n(34) + 1.2, n(35) - 0.6
while t < t_end:
    g = -18 + 8 * (t - (n(34) + 1.2)) / (t_end - (n(34) + 1.2))   # gets louder as the Suns fill in
    hit(POP7, t, g, "Suns fill in: soft pop", 0.001, 0.05)
    t += 0.15
sweep(RISE, n(35) + 1.5, n(36) - 0.3, -12, "collapse: riser reversed", fi=0.5, fo=0.2, rev=True)
hit(pitch(HIT_MID, -10), n(36) - 0.3, -6, "collapse: deep hit", 0.002, 0.8)

# ---- whale signal, elephant, buckle
t = n(37) + 0.8
while t < n(38):
    hit(ZAP, t, -12, "whale signal: zap", 0.001, 0.1)
    hit(POP7, t + 0.05, -14, "whale signal: pop", 0.001, 0.06)
    t += 1.4
sweep(pitch(RISE, -14), n(38) + 1.5, n(38) + 4.5, -12, "elephant grows: slow riser", fi=0.5, fo=0.3)
hit(THUMP_HEAVY, n(38) + 5.5, -6, "legs buckle: heavy thump", 0.002, 0.5)
# chart card (replaces the white bars): soft glassy whoosh in, soft pops as the three curves pass x1.5 / x1.8 / x2, a low soft whoosh out
hit(pitch(WHOOSH_SOFT, 3), n(38) + 0.85, -17, "chart card slides in: soft whoosh", 0.01, 0.4)
for i, dt in enumerate([2.3, 3.4, 4.7]): hit(pitch(lib("pop/" + sorted(p.name for p in (LIB / "pop").iterdir())[0], af="lowpass=f=2500"), 2 + 2 * i), n(38) + dt, -21, f"chart curve tick {i + 1}: soft pop", 0.002, 0.2)
hit(pitch(WHOOSH_SOFT, -3), n(39) - 0.75, -19, "chart card out: soft whoosh", 0.01, 0.4)

# ---- the landscapes, the star, the black hole, back to Earth
hit(WHOOSH_SOFT, n(40), -14, "soft whoosh", 0.01, 0.3)
sweep(pitch(RISE, -6), n(41), n(42) - 0.6, -12, "riser: the star", fi=0.3, fo=0.3)
hit(HIT_WARM, n(42) - 0.6, -9, "star lights up: warm hit", 0.002, 0.5)
sweep(pitch(RISE, -10), n(42) + 1.2, n(42) + 3.0, -11, "black hole: riser reversed", fi=0.3, fo=0.2, rev=True)
hit(pitch(HIT_MID, -10), n(42) + 3.0, -6, "black hole: deep hit", 0.002, 0.8)
hit(WHOOSH_THIN, n(43) + 0.6, -14, "second landscape slides in", 0.01, 0.3)
hit(pitch(WHOOSH_LONG, -12), n(45) + 0.6, -10, "long falling whoosh back to Earth", 0.3, 1.2)
hit(pitch(THUMP_SOFT, -4), END - 0.3, -14, "final soft thump", 0.002, 0.3)

track = track[:int(END * SR)]

# ---- H3 cue list (v2 opening, new numbering): soft and low, real recordings only; missing sounds are listed in the report
SFX_SRC = REPO / "src/assets/sfx"
SFX_LONG = ROOT / "assets/sfx-long"        # real Wikimedia Commons recordings for the H3b pass (CC BY 4.0 / public domain)
ROOT_MUSIC = ROOT / "assets/music/frozen-star.mp3"
AMB = load(SFX_SRC / "ambience-sunny.wav")
RUMBLE_LP = load(SFX_SRC / "rumble-distant.wav", af="lowpass=f=600")
AIR = load(SFX_SRC / "air-swell.wav")
POP_SOFT = load(SFX_SRC / "pop-soft.wav", af="lowpass=f=2000")
MUSIC = load(ROOT_MUSIC)
WIND_SRC = load(SRC / "Birds_and_Wind_-_Ambient_1.ogg", ss=5, dur=20, af="highpass=f=150,lowpass=f=3500")
WATER_SRC = lib("water/9d0ed2d4.mp3")
SW = pitch(RUMBLE_LP, -12)
# city morning bed (ambience-sunny.wav stands in: no city recording owned)
BREEZE = load(SFX_LONG / "Gentle_breeze_and_birds_singing.ogg")
TUNNEL = load(SFX_LONG / "WWS_TheStationTunnelOfTheTampereStation.ogg", ss=4, dur=20, af="lowpass=f=500")   # 4 s-24 s: lowest peak-to-mean gap
sweep(BREEZE, n(3) - 0.15, n(8) + 1.0, -44, "city bed: gentle breeze and birds (public domain), very low", fi=1.0, fo=2.0, xf=0.5)
NYC = load(SFX_LONG / "bsb-0608-street-and-roads.mp3", af="highpass=f=60")   # BigSoundBank #0608 "Street and Roads" (CC0): live traffic, engines, horns
sweep(NYC, n(3) - 0.15, n(8) + 1.0, float(__import__("os").environ.get("NYDB", -3)), "city bed: live street traffic (BigSoundBank 0608, CC0)", fi=1.0, fo=2.5, xf=1.0)
sweep(TUNNEL, n(3) - 0.15, n(8) + 1.0, -44, "distant city rumble: Tampere tunnel, lowpass 500 Hz (CC BY 4.0)", fi=1.0, fo=2.0, xf=0.5)
# growth swells, low and slow (rumble-distant pitched down, low-passed)
sweep(SW, n(4) + 0.5, n(4) + 9.5, -20, "growth swell (main)", fi=3.0, fo=3.0, xf=0.5)
sweep(SW, n(8) + 0.3, n(8) + 4.3, -22, "growth swell", fi=1.5, fo=1.5, xf=0.5)
sweep(SW, n(10), n(10) + 5.0, -22, "growth swell", fi=1.5, fo=1.5, xf=0.5)
sweep(SW, n(11) + 0.5, n(11) + 5.5, -22, "growth swell", fi=1.5, fo=1.5, xf=0.5)
sweep(SW, n(14), n(14) + 3.0, -22, "growth swell", fi=1.0, fo=1.0, xf=0.5)
sweep(SW, n(15) + 2.6, n(15) + 5.6, -22, "growth swell", fi=1.0, fo=1.0, xf=0.5)
# music bed: Frozen Star (Kevin MacLeod, CC BY 4.0); fades 3 s in, 4 s out; the ducker below adds the dip while speaking
sweep(MUSIC, n(4), n(17) + 1.0, float(__import__("os").environ.get("MDB", 4)), "music bed (Frozen Star)", fi=3.0, fo=4.0, xf=1.0)
# step: one soft footfall at the end of the line, then the car (creak + scrub: no recording owned, skipped)
hit(pitch(THUMP_SOFT, -8), e(6) - 0.3, -10, "footfall", 0.005, 0.3)
# glass: soft touch (pop-soft stands in: no glass-touch recording owned)
hit(POP_SOFT, n(7) + 1.6, -22, "hand on glass (pop-soft, 6 dB quieter, lowpass 2 kHz)", 0.002, 0.2)
# wind bed that thins and quiets from n8 to n14, harbour water very low n8 to n10
d_ = int((n(14) - n(8)) * SR); seg = loop(WIND_SRC, d_, xf=0.5) * env(d_, [(0, -18), (d_ / SR, -30)])
put(fade(seg, 1.0, 1.0), n(8), 0, "wind bed thinning n8 to n14")
sweep(WATER_SRC, n(8), n(10), -30, "harbour water, very low", fi=1.0, fo=1.0, xf=0.4)
# clouds: soft air hush n11+1.0 to n12
sweep(AIR, n(11) + 1.0, n(12), -18, "air hush (clouds)", fi=0.3, fo=0.3, xf=0.1)
# jet fly-by (WHOOSH stands in: no jet recording owned): loudest point at n13 + 0.3 + 0.5 * (E.n13 + 3.1 - n13)
t_peak = n(13) + 0.3 + 0.5 * (e(13) + 3.1 - n(13))
JET_ALL = load(SFX_LONG / "WWS_SaabJ35DDraken8211passingtwotimes.ogg", af="lowpass=f=3000")   # CC BY 4.0, two passes in the file
mono = JET_ALL.mean(1); w_ = int(0.5 * SR); env_ = np.sqrt(np.convolve(mono ** 2, np.ones(w_) / w_, "same"))
first = int(np.argmax(env_ > 0.5 * env_.max()))                       # start of the first pass
pass_peak = first + int(np.argmax(env_[first:first + int(8 * SR)]))   # loudest point of that pass
seg_jet = JET_ALL[max(0, pass_peak - 5 * SR):pass_peak + 5 * SR]
put(fade(seg_jet, 0.5, 0.5), t_peak - (pass_peak - max(0, pass_peak - 5 * SR)) / SR, -10, "jet fly-by: one pass, lowpass 3 kHz, loudest point on the cue (Saab Draken, CC BY 4.0)")
# space: very low distant rocket rumble, fading under the Sun arrival
sweep(pitch(RUMBLE_LP, -18), n(14) + 1.0, n(17), -24, "distant rocket rumble (stand-in: rumble-distant)", fi=2.0, fo=2.0, xf=0.5)
# cockpit hum n12 -> n13: steadier tram interior (Tarpan), lowpass 800 Hz, 3 semitones down, quiet (CC BY 4.0)
COCK = pitch(load(SFX_LONG / "WWS_FSRTarpan233vancarinterior.ogg", af="lowpass=f=800"), -3)
sweep(COCK, n(12), n(13), -28, "cockpit hum (Tarpan tram interior, lowpass 800, -3 st)", fi=0.15, fo=0.15, xf=0.5)

# ---- narrator, ducking (same logic as make.py: SFX dip while the narrator speaks, impacts stay up)
VO = ROOT / "assets/voice-long/vo.wav"
vo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(VO), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                  capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
voice = np.zeros_like(track); voice[:len(vo)] = vo[:len(track)]
lev = np.sqrt(np.convolve(voice.mean(1) ** 2, np.ones(1440) / 1440, "same"))
act = np.clip((20 * np.log10(lev + 1e-6) + 45) / 15, 0, 1)
dk = np.zeros_like(act); a_, r_ = 1 - np.exp(-1 / (0.03 * SR)), 1 - np.exp(-1 / (0.35 * SR))
for i in range(1, len(act)): dk[i] = dk[i - 1] + ((a_ if act[i] > dk[i - 1] else r_) * (act[i] - dk[i - 1]))
LAND = [e(6) - 0.3, e(16) + 1.6, n(36) - 0.3, n(42) + 3.0, END - 0.3]
keep = np.zeros(len(track))
for s in LAND: keep[int((s - 0.05) * SR):int((s + 0.5) * SR)] = 1
sfx = track * db(SFX_GAIN - 3 * dk * (1 - keep))[:, None]

OUT.mkdir(parents=True, exist_ok=True)
tmp = Path(tempfile.mkdtemp())
def write(a, p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(p)],
                                input=a.astype(np.float32).tobytes(), check=True)
write(sfx, OUT / "giant-light-long-sfx.wav")
mix = voice + sfx; write(mix, tmp / "mix-raw.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp / "mix-raw.wav"), "-af", "ebur128", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
gain = -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "mix-raw.wav"), "-af", f"volume={gain}dB,alimiter=limit=0.85:level=false",
                "-c:a", "pcm_s24le", str(OUT / "giant-light-long-mix.wav")], check=True)
on = dk > 0.8
vr = 20 * np.log10(np.sqrt(np.mean(voice[on] ** 2)) + 1e-9); sr_ = 20 * np.log10(np.sqrt(np.mean(sfx[on] ** 2)) + 1e-9)
print(f"master gain {gain:.1f} dB; sfx {vr - sr_:.1f} dB under the voice while speaking; END {END:.2f} s; {len(log)} cues")
(OUT / "sfx-cues-long.json").write_text(json.dumps(log, indent=1))
