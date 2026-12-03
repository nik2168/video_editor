# real recordings only (CC0 freesound + the Charkhi set); voice on top. out: assets/audio/mix.wav + videos/alkemade-fall/assets/sfx/sfx.wav
import subprocess, numpy as np
from pathlib import Path
R = Path("/Users/nikhilkoshal/Documents/video_editor"); P = R / "src/hyperframes/videos/alkemade-fall/assets"; V = R / "videos/alkemade-fall/assets"; CD = R / "src/hyperframes/videos/charkhi-dadri/assets/sfx-cd"; LB = R / "src/assets/sfx-library"; SR = 48000; END = 59.74; N = int(END * SR)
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
def E(f, t, db, ss=0, d=2.5, af=None, fo=.3):   # event at an absolute peak
    a = ld(f, ss, d, af); a = a / (abs(a).max() + 1e-9) * g(db); k = min(len(a), int(fo * SR)); a[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(t * SR); n = min(len(a), N - i); ev[i:i+n] += a[:n]
X = P / "sfx"; wind = X / "arctic.mp3"; WF = "highpass=f=120,lowpass=f=5200"
B(wind, 0, 6.2, -22, .02, .2, 4, 30, WF); B(X / "prop.mp3", 0, 6.2, -34, .05, .3, 8, 12)
B(X / "prop.mp3", 6.0, 14.8, -23, .2, .15, 6, 14); B(X / "prop.mp3", 14.6, 19.7, -27, .1, .1, 6, 14, "lowpass=f=420"); B(X / "prop.mp3", 19.5, 22.8, -23, .1, .1, 9, 12)
B(CD / "fireroar.mp3", 21.0, 22.8, -23, .4, .1, 2, 12); B(CD / "fireroar.mp3", 22.6, 28.2, -20, .05, .1, 4, 14); B(X / "prop.mp3", 22.6, 28.2, -31, .1, .1, 6, 14, "lowpass=f=420")
B(X / "prop.mp3", 28.1, 31.0, -25, .05, .3, 10, 12); B(wind, 28.1, 31.0, -26, .1, .1, 20, 20, WF); B(CD / "fireroar.mp3", 28.1, 31.2, -29, .1, .4, 6, 12)
B(wind, 30.8, 38.0, -20, .25, .5, 8, 30, WF); B(CD / "pinewind-nicotep.mp3", 37.9, 40.8, -32, .3, .1, 5, 20); B(wind, 40.6, 43.4, -23, .1, .04, 30, 20, WF); B(CD / "pinewind-nicotep.mp3", 43.4, 56.4, -32, .4, .3, 5, 30); B(CD / "fireroar.mp3", 54.1, 56.4, -38, .3, .2, 3, 12, "lowpass=f=900"); B(CD / "roomtone-soup.mp3", 56.3, END, -42, .2, .3, 3, 12)
wh = LB / "whoosh/1fbddd97.mp3"; E(wh, .2, -13); E(wh, 19.9, -12); E(CD / "boeing-flyby-inspectorj.wav", 19.8, -10, 4, 2.6, "highpass=f=90"); E(X / "gun.mp3", 20.05, -8, 0, 1.5); E(CD / "clatter-entoclash.mp3", 20.4, -14, 0, 1.2); E(CD / "farexp-ecfike.mp3", 21.2, -8, 0, 2.2)
E(CD / "metalslam-mickyman.mp3", 22.75, -14, 0, .9); E(X / "flamewind.mp3", 23.0, -11, 0, 2.2); E(CD / "steel-scrap.ogg", 29.4, -20, 2, 1.1, "lowpass=f=1800"); E(wh, 30.85, -9, 0, 2)
for t, d in ((40.85, -9), (41.5, -8), (42.15, -9), (42.7, -8)): E(X / "branch1.mp3", t, d, 0, .6)
E(X / "branches.mp3", 41.0, -12, 2, 2.1); E(X / "twigs.mp3", 41.9, -13, 0, 1.4); E(LB / "thump/cf6310c4.mp3", 43.4, -4, 0, 1.0, "lowpass=f=900"); E(X / "snowstep.mp3", 43.42, -8, 12, 1.0)
for i, t in enumerate((47.95, 48.45, 48.95)): E(X / "snowstep.mp3", t, -15, 20 + i * 3, .6)
for i, t in enumerate((51.0, 51.6, 52.2, 52.8, 53.4)): E(X / "snowstep.mp3", t, -17, 40 + i * 4, .55)
E(CD / "steel-scrap.ogg", 56.7, -19, 5, 1.2, "lowpass=f=2600"); E(CD / "clatter-entoclash.mp3", 58.0, -24, .2, .6)
vo = ld(V / "voice/voice.wav", 0, None, "highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9"); vo = np.vstack([vo, np.zeros((max(0, N - len(vo)), 2))])[:N]
e = np.convolve(np.abs(vo).mean(1), np.ones(SR // 8) / (SR // 8), "same"); duck = np.clip(e / .03, 0, 1)[:, None]; sfx = bed * g(-3.5 * duck) + ev * g(-2 * duck); mix = vo * g(1) + sfx
mix = np.tanh(mix * 1.02) if abs(mix).max() > .98 else mix
def wr(f, a): f.parent.mkdir(parents=True, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11" if f.name == "mix.wav" else "anull", "-ar", str(SR), str(f)], input=a.astype(np.float32).tobytes(), check=True)
wr(P / "audio/mix.wav", mix); wr(V / "sfx/sfx.wav", sfx)
for t in range(0, 59, 4): s_ = slice(t * SR, (t + 4) * SR); print(t, "voice %.0f sfx %.0f" % (20 * np.log10(rms(vo[s_])), 20 * np.log10(rms(sfx[s_]))))
