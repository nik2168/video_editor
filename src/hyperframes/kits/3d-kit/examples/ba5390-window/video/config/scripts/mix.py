# BA 5390 SFX: real recordings only (CC0 freesound in assets/sfx + the Charkhi/Alkemade sets), voice on top, -14 LUFS.
# out: src/.../assets/audio/mix.wav + videos/ba5390-window/assets/sfx/sfx.wav.  Cue times from assets/main.js + beats.js.
import subprocess, numpy as np
from pathlib import Path
R = Path("/Users/nikhilkoshal/Documents/video_editor"); P = R / "src/hyperframes/videos/ba5390-window/assets"; V = R / "videos/ba5390-window/assets"
CD = R / "src/hyperframes/videos/charkhi-dadri/assets/sfx-cd"; AK = R / "src/hyperframes/videos/alkemade-fall/assets/sfx"; LB = R / "src/assets/sfx-library"; X = P / "sfx"
SR = 48000; END = 68.4; N = int(END * SR)
def ld(f, ss=0, d=None, af=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", str(f)] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
rms = lambda a: np.sqrt((a ** 2).mean() + 1e-12); g = lambda d: 10 ** (d / 20)
bed, ev = np.zeros((N, 2)), np.zeros((N, 2))
def loop(a, n):
    x = int(.3 * SR); w = np.sqrt(np.linspace(0, 1, x))[:, None]; o = np.zeros((n + len(a), 2)); p = 0; a = a.copy(); a[:x] *= w; a[-x:] *= w[::-1]
    while p < n: o[p:p+len(a)] += a; p += len(a) - x
    return o[:n]
def B(f, t0, t1, db, fi=.15, fo=.2, ss=0, d=20, af=None):   # bed at an absolute RMS
    a = ld(f, ss, d, af); n = int((t1 - t0) * SR); a = loop(a, n) if len(a) < n else a[:n]; a = a / rms(a) * g(db); k = int(fi * SR); a[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(t0 * SR); n = min(n, N - i); bed[i:i+n] += a[:n]
def E(f, t, db, ss=0, d=2.5, af=None, fo=.3, fi=0):   # event at an absolute peak
    a = ld(f, ss, d, af); a = a / (abs(a).max() + 1e-9) * g(db); k = min(len(a), int(fo * SR)); a[-k:] *= np.linspace(1, 0, k)[:, None]
    if fi: k = int(fi * SR); a[:k] *= np.linspace(0, 1, k)[:, None]
    i = int(t * SR); n = min(len(a), N - i); ev[i:i+n] += a[:n]
wind, flame, hum, jin = AK / "arctic.mp3", AK / "flamewind.mp3", CD / "cabin-ticashfield.mp3", CD / "jetint-craigsmith.mp3"
WF, HUM = "highpass=f=120,lowpass=f=5200", "lowpass=f=700"
wh, wh2 = LB / "whoosh/1fbddd97.mp3", LB / "whoosh/cf4637ab.mp3"

# 0-4.47 hook: captain on the roof at altitude, then 4.47-7.4 exterior flyby
B(wind, 0, 4.7, -22, .02, .4, 4, 30, WF); B(hum, 0, 7.5, -31, .02, .4, 3, 20, HUM)
E(X / "fs805169.mp3", 4.2, -11, 0.2, 3.4, "highpass=f=60", 1.0, .3); E(wh, 4.4, -16)
B(wind, 4.5, 7.5, -30, .3, .3, 20, 20, WF)
# 7.4-17.25 night hangar + screw macro: room tone, hand screwdriver turns (one LTT turn per drive: 0.2 s twist), driver lift, screws rising
B(X / "fs848926.mp3", 7.4, 17.3, -40, .25, .3, 60, 30, "highpass=f=60"); B(CD / "roomtone-soup.mp3", 7.4, 17.3, -46, .25, .3, 3, 12)
TURN = [8.08, 9.12, 10.14]; k = 0
for c in range(10):
    for a in (0.38, 0.69, 1.0):
        t = 6.1 + 1.3 * c + a
        if 7.5 < t < 11.0: E(X / "fs698699.mp3", t - .02, -27 + 5 * (t - 7.4) / 3.6, TURN[k % 3], .34, "lowpass=f=3200", .1); k += 1
for i, a in enumerate((0.05, 0.42, 0.79)): E(X / "fs698699.mp3", 11.03 + a - .02, -17, TURN[i], .36, "lowpass=f=4200", .1)
E(X / "fs843142.mp3", 12.15, -24, 1.78, .35, "lowpass=f=3000", .15)
E(X / "fs843142.mp3", 13.5, -27, 20.9, 1.4, "lowpass=f=2600", .4, .2)
# 17.25-23.4 climb, chase from behind
E(wh2, 17.1, -15); B(hum, 17.25, 23.45, -24, .3, .05, 10, 20, "lowpass=f=1400"); B(wind, 17.25, 23.45, -31, .3, .05, 12, 20, WF)
# 23.4 window blows out: bang + air burst + pane slam + papers + decompression rush
E(CD / "farexp-ecfike.mp3", 23.38, -5, 0, 2.2, "lowpass=f=6000"); E(X / "fs138477.mp3", 23.4, -8, 0, .17, None, .05); E(CD / "metalslam-mickyman.mp3", 23.42, -15, 0, .8)
E(CD / "debris-xkeril.mp3", 23.5, -16, 0, 1.6, "lowpass=f=5000"); E(flame, 23.4, -9, 3.0, 2.4, WF, .8)
# cockpit wind (24.53-30.78, 35.4-39.07, 43.65-47.23), exterior dive (30.78-35.4), face in wind (39.07-43.65), engine shot (47.23-52.87)
B(wind, 23.45, 30.85, -20, .05, .2, 2, 30, WF); B(flame, 23.6, 30.85, -23, .4, .2, 4, 7, WF); B(jin, 23.45, 30.85, -29, .1, .2, 5, 30)
E(wh, 30.6, -14); B(wind, 30.78, 35.45, -24, .1, .2, 30, 25, WF); B(hum, 30.78, 35.45, -24, .2, .2, 20, 20, "lowpass=f=1800,volume=1")
B(CD / "boeing-flyby-inspectorj.wav", 31.5, 35.45, -27, 1.5, .2, 13, 6, "highpass=f=80")
B(wind, 35.4, 39.1, -21, .05, .15, 40, 25, WF); B(flame, 35.4, 39.1, -24, .1, .15, 4, 7, WF)
B(wind, 39.07, 43.7, -19, .05, .15, 10, 25, "highpass=f=150,lowpass=f=7000"); E(CD / "mars-wind.ogg", 39.0, -14, 5, 4.5, "highpass=f=120", 1.0, .4)
B(wind, 43.65, 47.3, -21, .05, .15, 25, 25, WF); B(flame, 43.65, 47.3, -24, .1, .15, 4, 7, WF)
B(wind, 47.23, 52.9, -21, .1, .2, 33, 25, WF); B(jin, 47.23, 51.9, -30, .2, .4, 15, 30); B(jin, 51.6, 52.95, -21, .3, .15, 30, 10, "highpass=f=200")
E(LB / "riser/dd07153a.mp3", 50.4, -24, 0, 1.6, "lowpass=f=3000", .3)
# 52.87-57.01 descent through cloud: calmer
E(wh2, 52.7, -16); B(wind, 52.87, 57.1, -26, .2, .3, 45, 20, "highpass=f=120,lowpass=f=3000"); B(hum, 52.87, 57.1, -27, .2, .3, 30, 15, HUM)
# 57.01-64.17 landing: exterior flyover peaking at touchdown 59.35, main gear thump, roll-out; breeze
E(X / "fs648468.mp3", 57.01, -9, 11.2, 7.3, "highpass=f=50", 1.2, .5); E(X / "fs447826.mp3", 59.3, -15, 55.55, 1.4, "lowpass=f=900", .6)
B(CD / "pinewind-nicotep.mp3", 57.01, 64.2, -40, .4, .3, 5, 20)
# 64.17-65.72 flying again, 65.72-68.4 calm cockpit, soft end
E(X / "fs805169.mp3", 63.9, -14, 0.4, 2.2, "highpass=f=60", .6, .3)
B(jin, 65.6, END, -33, .3, 1.2, 20, 10); B(CD / "roomtone-soup.mp3", 65.6, END, -44, .3, 1.2, 3, 10)

vo = ld(P / "voice/vo.wav", 0, None, "highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9"); vo = np.vstack([vo, np.zeros((max(0, N - len(vo)), 2))])[:N]
e = np.convolve(np.abs(vo).mean(1), np.ones(SR // 8) / (SR // 8), "same"); duck = np.clip(e / .03, 0, 1)[:, None]; sfx = bed * g(-4 * duck) + ev * g(-2 * duck); mix = vo * g(1) + sfx
mix = np.tanh(mix * 1.02) if abs(mix).max() > .98 else mix
def wr(f, a): f.parent.mkdir(parents=True, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11" if f.name == "mix.wav" else "anull", "-ar", str(SR), str(f)], input=a.astype(np.float32).tobytes(), check=True)
wr(P / "audio/mix.wav", mix); wr(V / "sfx/sfx.wav", sfx)
for t in range(0, 68, 4): s_ = slice(t * SR, (t + 4) * SR); print(t, "voice %.0f sfx %.0f" % (20 * np.log10(rms(vo[s_])), 20 * np.log10(rms(sfx[s_]))))
