"""giant-light sound (cue times = assets/beats.js B + assets/shots.js offsets)
old header: stone-drop sound: real recordings only (input/stone-drop/sfx-src, credits in assets/sfx/CREDITS.md), placed on the
picture's own times (assets/shots.js), ducked under the narrator, mastered to -14 LUFS / -1 dBTP.
usage: .venv/bin/python build/sfx/make.py [--bridge 7]   (--bridge: the 16:9 long version, story shifted, cat-end -> rain lead-in)
out: output/car-lightning/car-lightning-sfx.wav (+ -mix.wav = voice + sfx, mastered)   [-16x9 suffix with --bridge]"""
import subprocess, sys, json
from pathlib import Path
import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parents[2]; REPO = ROOT.parents[3]
SRC = REPO / "input/stone-drop/sfx-src"; OUT = REPO / "output/giant-light/short/stems"; LIB = REPO / "src/assets/sfx-library"
B = float(sys.argv[sys.argv.index("--bridge") + 1]) if "--bridge" in sys.argv else 0.0
END = 51.27


def load(name, ss=0.0, dur=None, af=None):
    """decode a source to stereo float32 @48k; ss/dur in seconds; af = extra ffmpeg filter chain"""
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(dur)] if dur else []) + ["-i", str(SRC / name)]
    if af: cmd += ["-af", af]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def db(x): return 10 ** (x / 20)
def env(n, pts):   # piecewise-linear gain in dB over the buffer: pts = [(t, dB), ...] in seconds from the buffer start
    t = np.arange(n) / SR; ts, ds = zip(*pts); return db(np.interp(t, ts, ds))[:, None]
def fade(a, fi=0.01, fo=0.05):
    a = a.copy(); n = len(a); i, o = int(fi * SR), int(fo * SR)
    if i: a[:i] *= np.linspace(0, 1, i)[:, None]
    if o: a[-o:] *= np.linspace(1, 0, o)[:, None]
    return a
def varispeed(a, rate):   # rate(t_out) -> playback speed; tape-stop / tape-start / pitch glides on REAL recordings
    n_out = int(len(a) / 0.3); t = np.arange(n_out) / SR; pos = np.cumsum(rate(t)) ; pos = pos[pos < len(a) - 1]
    i = pos.astype(int); f = (pos - i)[:, None]; return a[i] * (1 - f) + a[i + 1] * f
def loop(a, n, xf=0.25):   # loop a recording to n samples with an equal-power crossfade at every seam
    x = int(xf * SR); out = np.zeros((n, 2), np.float32); p = 0; w = np.sqrt(np.linspace(0, 1, x))[:, None]
    while p < n:
        seg = a.copy(); seg[:x] *= w; seg[-x:] *= w[::-1]; m = min(len(seg), n - p); out[p:p + m] += seg[:m]; p += len(a) - x
    return out


track = np.zeros((int(END * SR) + SR, 2), np.float32)
def put(a, t, g=0.0, label=""):
    i = int((t + B) * SR);
    if i < 0: a = a[-i:]; i = 0
    if not np.isfinite(a).all(): print("NaN in", label); a = np.nan_to_num(a)
    m = min(len(a), len(track) - i); track[i:i + m] += a[:m] * db(g); log.append((round(t + B, 2), label, g))

log = []
def lib(p, af=None): return load(str(LIB / p), af=af)
def pitch(a, st): return varispeed(a, lambda t: np.full_like(t, 2 ** (st / 12)))   # real recording, re-speed (slow-mo = lower + longer)

B_ = dict(n1=0.3, n2=7.96, n3=12.19, n4=14.57, n5=19.91, n6=26.97, n7=34.62, n8=44.95)
W_ = dict(sun2=9.85, earth2=11.77, eight4=15.57, earth4=17.62, one5=20.89, hundreds5=22.73, longer5=25.53, light6=29.06, ago6=33.6, signals7=37.46, speed7=40.34, years7=43.68, how8=47.6)
CL = REPO / "input/car-lightning/sfx-src"
N = int(END * SR)
# ---------------- ambience: harbour water + wind on Earth, a very low bed in space, harbour again for the loop
water = loop(lib("water/9d0ed2d4.mp3"), N + SR, xf=0.4); wind = load("Birds_and_Wind_-_Ambient_1.ogg", ss=5, dur=END + 2, af="highpass=f=150,lowpass=f=3500")
m = min(len(water), len(wind), N); bed = (water[:m] * db(-4) + wind[:m] * db(-8))
put(bed * env(m, [(0, 0), (1.2, 0), (2.6, -60), (END - 1.6, -60), (END - 0.4, 0), (END, 0)]), 0, -20, "harbour water + wind (Earth only)")
rum = loop(pitch(lib("riser/96a9062b.mp3"), -24), N + SR, xf=0.5)[:N]
put(rum * env(N, [(0, -60), (2.5, -60), (5, 0), (W_["how8"], 0), (END - 1, -60), (END, -60)]), 0, -30, "space: low bed")
# ---------------- growing fast: weight on frame 0, one long slowed riser, cloud whoosh, the Sun arriving at her shoulder
put(fade(pitch(lib("thump/47aa1d50.mp3"), -10), 0.001, 0.3), 0.02, -6, "frame 0 weight")
put(fade(pitch(lib("riser/96a9062b.mp3"), -14), 0.2, 0.4), 0.15, -11, "grow: city to space")
put(fade(pitch(lib("whoosh/7941e04f.mp3"), -9), 0.1, 0.8), 1.3, -11, "through the cloud deck")
put(fade(pitch(lib("riser/dd07153a.mp3"), -16), 0.3, 0.5), 4.6, -13, "grow: past the Moon, toward the Sun")
put(fade(pitch(lib("hit/f29163f7.mp3"), -9), 0.002, 0.6), B_["n2"] + 1.0, -8, "the Sun settles on her shoulder")
put(fade(pitch(lib("whoosh/7941e04f.mp3"), -5), 0.1, 0.6), W_["earth2"] - 1.4, -15, "camera rides the arm to the Earth")
put(fade(pitch(lib("pop/0f2793da.mp3"), -6), 0.001, 0.08), W_["earth2"] - 0.1, -12, "fingers touch the Earth")
put(fade(pitch(lib("whoosh/b7ae7822.mp3"), -2), 0.01, 0.2), B_["n3"] + 0.2, -14, "left hand: one second")
# ---------------- light Sun -> Earth with the timer
a, b = W_["eight4"] - 0.1, W_["earth4"] + 1.1
put(fade(pitch(lib("steam/d25c1633.mp3"), 5), 0.05, 0.3), a, -15, "light leaves the Sun")
for i in range(int((b - a) / 0.22)): put(fade(lib("click/c282a8c6.mp3"), 0.001, 0.03), a + i * 0.22, -21, "timer tick")
put(fade(pitch(lib("pop/0f2793da.mp3"), -3), 0.001, 0.06), b, -9, "light arrives: 8:19")
# ---------------- the impossible one-second raise
g = W_["one5"] - 0.05
put(fade(pitch(lib("whoosh/1fbddd97.mp3"), 2), 0.005, 0.2), g, -8, "the other arm sweeps up in a second")
put(fade(pitch(lib("hit/117fb482.mp3"), 2), 0.001, 0.2), W_["hundreds5"] + 0.25, -10, "needle hits the stop")
for i, t in enumerate((W_["longer5"] - 1.2, W_["longer5"] - 0.95)): put(fade(pitch(lib("whoosh/2068f6d9.mp3"), 3 - 2 * i), 0.005, 0.1), t, -12, "struck out")
# ---------------- the hand she sees
put(fade(pitch(lib("whoosh/7941e04f.mp3"), -4), 0.08, 0.6), W_["light6"] - 0.6, -17, "delayed hand fades in")
put(fade(lib("pop/0f2793da.mp3"), 0.001, 0.06), W_["ago6"] - 1.6, -13, "8 min ago label")
# ---------------- brain hologram, wiring, nerve signal (real spark, slowed), arrival
put(fade(pitch(lib("riser/dd07153a.mp3"), -5), 0.2, 0.3), B_["n7"] + 0.2, -17, "brain hologram on")
sp = load(str(CL / "tesla-spark.wav"))
hum = loop(pitch(sp, -14), int((B_["n8"] - B_["n7"] - 1.2) * SR), xf=0.1); put(fade(hum, 0.6, 0.6), B_["n7"] + 1.4, -29, "wiring hum (real spark, very slow)")
a, b = W_["signals7"] + 0.9, W_["years7"] - 0.2
cr = loop(pitch(sp, -7), int((b - a) * SR), xf=0.1)
put(fade(cr, 0.3, 0.4) * env(len(cr), [(0, -8), (b - a, 0)]), a, -18, "the order to move crawls down the arm")
put(fade(pitch(lib("zap/0949f756.mp3"), -5), 0.001, 0.1), a, -12, "signal leaves the brain")
put(fade(pitch(lib("pop/0f2793da.mp3"), -5), 0.001, 0.08), b, -9, "47 years: reaches the fingers")
# ---------------- back to Earth for the loop
put(fade(pitch(lib("whoosh/7941e04f.mp3"), -12), 0.3, 1.2), W_["how8"] + 0.3, -10, "falling back to Earth")
put(fade(pitch(lib("riser/dd07153a.mp3"), -14)[::-1].copy(), 0.2, 0.5), W_["how8"] + 0.2, -14, "shrinking (riser reversed)")
LAND = [(0.02, 1, ""), (B_["n2"] + 1.0, 1, ""), (g, 1, "")]

track = track[:int(END * SR)]
vo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/voice/vo.wav"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
vo = np.frombuffer(vo, np.float32).reshape(-1, 2); voice = np.zeros_like(track); voice[:len(vo)] = vo[:len(track)]
lev = np.sqrt(np.convolve(voice.mean(1) ** 2, np.ones(1440) / 1440, "same"))
act = np.clip((20 * np.log10(lev + 1e-6) + 45) / 15, 0, 1)
dk = np.zeros_like(act); a_, r_ = 1 - np.exp(-1 / (0.03 * SR)), 1 - np.exp(-1 / (0.35 * SR))
for i in range(1, len(act)): dk[i] = dk[i - 1] + ((a_ if act[i] > dk[i - 1] else r_) * (act[i] - dk[i - 1]))
keep = np.zeros(len(track))
for s in [x[0] for x in LAND]: keep[int((s - 0.05) * SR):int((s + 0.5) * SR)] = 1
sfx = track * db(5 - 3 * dk * (1 - keep))[:, None]
OUT.mkdir(parents=True, exist_ok=True)
def write(a, p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(p)], input=a.astype(np.float32).tobytes(), check=True)
write(sfx, OUT / "giant-light-sfx.wav")
mix = voice + sfx; write(mix, OUT / ".mix-raw.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(OUT / ".mix-raw.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
import re; g = -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / ".mix-raw.wav"), "-af", f"volume={g}dB,alimiter=limit=0.89:level=false", "-c:a", "pcm_s24le", str(OUT / "giant-light-mix.wav")], check=True)
(OUT / ".mix-raw.wav").unlink()
on = dk > 0.8; vr = 20 * np.log10(np.sqrt(np.mean(voice[on] ** 2)) + 1e-9); sr_ = 20 * np.log10(np.sqrt(np.mean(sfx[on] ** 2)) + 1e-9)
print(f"gain {g:.1f} dB; sfx {vr - sr_:.1f} dB under the voice while speaking")
json.dump(log, open(OUT / "sfx-cues.json", "w"), indent=0); print(len(log), "cues")
