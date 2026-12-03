# Gimli Glider SFX: real recordings only (CC0 Freesound in the project's assets/sfx, the BA 5390 / Charkhi / Alkemade sets, the sfx library),
# voice on top, no music (Shorts rule), -14 LUFS.  Cue times = assets/beats.js T keys (v3 Michael take, 90.9 s).  Run: .venv/bin/python videos/gimli-glider/config/scripts/mix.py
# out: src/.../gimli-glider/assets/audio/mix.wav (render audio) + videos/gimli-glider/assets/sfx/sfx.wav (SFX stem)
import re, subprocess, numpy as np
from pathlib import Path
R = Path("/Users/nikhilkoshal/Documents/video_editor"); P = R / "src/hyperframes/videos/gimli-glider/assets"; V = R / "videos/gimli-glider/assets"
X = P / "sfx"; BA = R / "src/hyperframes/videos/ba5390-window/assets/sfx"; CD = R / "src/hyperframes/videos/charkhi-dadri/assets/sfx-cd"; AK = R / "src/hyperframes/videos/alkemade-fall/assets/sfx"; LB = R / "src/assets/sfx-library"
src = (P / "beats.js").read_text(); T = {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", src.split("T = {")[1])}; END = float(re.search(r"DUR = ([\d.]+)", src)[1])
TD = T["slid"] + 1.3   # touchdown (main.js)
SR = 48000; N = int(END * SR)
def ld(f, ss=0, d=None, af=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", str(f)] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
rms = lambda a: np.sqrt((a ** 2).mean() + 1e-12); g = lambda d: 10 ** (d / 20)
bed, ev = np.zeros((N, 2)), np.zeros((N, 2))
def loop(a, n):
    x = int(.3 * SR); w = np.sqrt(np.linspace(0, 1, x))[:, None]; o = np.zeros((n + len(a), 2)); p = 0; a = a.copy(); a[:x] *= w; a[-x:] *= w[::-1]
    while p < n: o[p:p + len(a)] += a; p += len(a) - x
    return o[:n]
def B(f, t0, t1, db, fi=.15, fo=.2, ss=0, d=20, af=None):   # bed at an absolute RMS
    t1 = min(t1, END); a = ld(f, ss, d, af)
    if len(a) < SR: a = ld(f, 0, d, af)   # offset past the end of a short recording: start from 0
    n = int((t1 - t0) * SR); a = loop(a, n) if len(a) < n else a[:n]; a = a / rms(a) * g(db)
    k = int(fi * SR); a[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(t0 * SR); bed[i:i + n] += a
def E(f, t, db, ss=0, d=2.5, af=None, fo=.3, fi=0):   # event at an absolute peak
    a = ld(f, ss, d, af); a = a / (abs(a).max() + 1e-9) * g(db); k = min(len(a), int(fo * SR)); a[-k:] *= np.linspace(1, 0, k)[:, None]
    if fi: k = int(fi * SR); a[:k] *= np.linspace(0, 1, k)[:, None]
    i = int(t * SR); n = min(len(a), N - i); ev[i:i + n] += a[:n]
wind, flame, jin, cabin, mars = AK / "arctic.mp3", AK / "flamewind.mp3", CD / "jetint-craigsmith.mp3", CD / "cabin-ticashfield.mp3", CD / "mars-wind.ogg"
WF = "highpass=f=120,lowpass=f=5200"; wh, wh2 = LB / "whoosh/1fbddd97.mp3", LB / "whoosh/cf4637ab.mp3"
jet = X / "fs820320.mp3"   # Air North 737 take-off: full-power engine roar from ~30 s

C0 = T["carrace"]; LAUNCH = C0 - 0.2; PASS = LAUNCH + 2.2   # race: grid launch, the lead car passes the low camera (main.js drive/RACEK)
# 0 - T.both: the pull-out to 41,000 ft. High-altitude wind + a far jet drone; one whoosh as the camera rockets out
B(wind, 0, T["both"] + .1, -23, .02, .25, 4, 30, WF); B(jet, 0, T["both"] + .1, -30, .02, .25, 40, 20, "lowpass=f=900")
E(wh2, 0.1, -15); E(LB / "riser/dd07153a.mp3", T["feet"] - .1, -25, 0, 1.4, "lowpass=f=3500", .4)
# T.both - T.fuel: the engine close-up: roar, then it winds down on "stopped"; then the silent orbit, only wind
cut = T["stopped"] - .3
B(jet, T["both"], cut + 1.1, -15, .08, 1.1, 34, 20, "highpass=f=40"); B(wind, T["both"], T["reason"] + .1, -26, .1, .2, 12, 30, WF)
E(X / "fs686697.mp3", cut - .1, -11, 0, 5, "lowpass=f=6000", 1.5); E(X / "fs619793.mp3", cut, -18, 0, 4, "lowpass=f=4000", 1.2)
E(mars, cut + .9, -20, 5, 3.5, "highpass=f=120", 1.0, .6); E(wh, T["fuel"] - .2, -21)
# Montreal ramp (morning): airport ambience from the establishing shot to takeoff, a jet idling far off
B(X / "fs680663.mp3", T["reason"], T["half"] + .1, -29, .3, .3, 5, 30); B(jet, T["reason"], T["gauges"] + .1, -34, .3, .2, 60, 20, "lowpass=f=700")
E(wh2, T["reason"] - .15, -20)
# gauges: cockpit hum + the cabin ding over the blank fuel screen (ramp ambience ducked under it)
B(cabin, T["gauges"], T["hand"] + .1, -31, .1, .2, 3, 10, "lowpass=f=1500"); E(X / "fs845147.mp3", T["gauges"] + .25, -15, 0, 1.7)
# the dripstick: a metal click as it unlocks and slides, then the clipboard: soft pops for the numbers on the card
E(LB / "click/ea9dc47e.mp3", T["hand"] + .05, -19); E(CD / "metalslam-mickyman.mp3", T["hand"] + .15, -30, 0, .4, "highpass=f=1500", .2)
E(wh, T["mistake"] - .15, -22); E(LB / "pop/130a70f2.mp3", T["used"] - .05, -17); E(LB / "pop/86a83b0f.mp3", T["pounds"] - .05, -18); E(LB / "pop/7b1f829e.mp3", T["half"] + .05, -20); E(LB / "pop/130a70f2.mp3", T["conv"], -19)
# takeoff: a real 737 lift-off
E(wh, T["half"] - .2, -17); B(X / "fs536510.mp3", T["half"], T["ontario"] + .1, -20, .05, .4, 8, 12)
# mid-journey: cruise drone; left engine dies on "left", the right one on "right"
B(wind, T["ontario"], T["screens"] + .1, -24, .1, .2, 20, 30, WF); B(jet, T["ontario"], T["right"] + 1.0, -24, .1, .9, 50, 20, "lowpass=f=1200")
E(X / "fs686697.mp3", T["left"] - .05, -15, 0, 4, "lowpass=f=5000", 1.2); E(X / "fs619793.mp3", T["right"] + .05, -16, 0, 4, "lowpass=f=4000", 1.2)
# cockpit goes dark: the warning beep + a power-down
B(cabin, T["screens"], T["prop"] + .1, -33, .1, .2, 6, 10, "lowpass=f=1200"); E(X / "fs882941.mp3", T["black"] - .05, -14, 0, 2.5); E(X / "fs619793.mp3", T["black"] - .15, -22, 0, 1.5, "highpass=f=200", .5)
# RAT drops out: door clunk + the propeller whirr in the airflow; the long glide = only wind
B(wind, T["prop"], T["copilot"] + .1, -22, .1, .2, 30, 30, WF); E(CD / "metalslam-mickyman.mp3", T["prop"] + .45, -19, 0, .8, "lowpass=f=4000")
B(AK / "prop.mp3", T["prop"] + .7, T["winnipeg"] + .1, -27, .6, .3, 2, 10, "highpass=f=300,lowpass=f=6000"); E(wh2, T["winnipeg"] - .15, -18)
# co-pilot remembers (cockpit), then the 1950s base: memory = muffled, a far jet run-up, wind over the apron, the Sabre fly-by that wipes to 1983
B(cabin, T["copilot"], T["base"] + .1, -33, .1, .2, 9, 10, "lowpass=f=1200"); E(LB / "riser/dd07153a.mp3", T["base"] - .6, -26, 0, 1.2, "lowpass=f=2500", .4)
B(wind, T["base"], T["nobody"] + .2, -27, .3, .2, 40, 30, WF + ",lowpass=f=2500"); B(jet, T["base"], T["nobody"] - .3, -31, .5, .4, 20, 20, "lowpass=f=600,aecho=0.8:0.6:120:0.3")
E(CD / "boeing-flyby-inspectorj.wav", T["nobody"] - 1.1, -12, 4, 2.6, "highpass=f=120", .8, .2); E(wh, T["nobody"] - .3, -16)
# 1983 race: crowd bed, revs on the grid, the launch (4 cars), the pass-by at the lens, cheer, then the silent jet overhead
B(X / "fs816120.mp3", T["nobody"], T["glider"] + .1, -27, .5, .3, 10, 40)
E(X / "fs728811.mp3", T["race"] + .4, -16, 0, 2.2, None, .5); E(X / "fs794264.mp3", C0 - 1.2, -19, 2, 1.6, None, .4)
E(X / "fs678961.mp3", LAUNCH - .1, -13, 0, 6, None, 1.0); E(X / "fs774265.mp3", LAUNCH, -18, 0, 1.0, "lowpass=f=4000", .5)
E(X / "fs819494.mp3", PASS - 1.4, -12, 0, 3.5, None, 1.0); E(X / "fs845594.mp3", LAUNCH + .3, -21, 0, 5, None, 1.5, .3)
B(wind, PASS + .6, T["glider"] + .1, -30, .4, .2, 45, 30, WF); E(wh, T["glider"] - .35, -19)
# the captain (cockpit), then the slip: rushing air, a wind gust as it slides past
B(cabin, T["glider"], T["high"] + .1, -33, .1, .2, 12, 10, "lowpass=f=1200"); B(wind, T["glider"], T["high"] + .1, -29, .1, .2, 50, 30, WF)
B(flame, T["high"], TD + .2, -21, .1, .2, 4, 7, WF); B(wind, T["high"], TD + .2, -24, .1, .2, 60, 30, WF); E(mars, T["slid"] - .3, -15, 5, 2.6, "highpass=f=120", .8, .3)
# touchdown: tyre screech + gear thump, two tyres blow, the nose gear folds, the nose scrapes, the stop
E(X / "fs774265.mp3", TD - .02, -13, 0, 1.5); E(BA / "fs447826.mp3", TD, -13, 55.55, 1.4, "lowpass=f=900", .6); E(X / "fs675915.mp3", TD + .1, -17, 3, 2.0, None, .6)
E(LB / "pop/0f2793da.mp3", TD + .35, -14, 0, .6, "lowpass=f=3000"); E(LB / "pop/57fc1a1b.mp3", TD + .55, -15, 0, .6, "lowpass=f=3000")
E(CD / "metalslam-mickyman.mp3", T["collapsed"] - .05, -11, 0, 1.0); E(CD / "debris-xkeril.mp3", T["collapsed"], -18, 0, 1.2, "lowpass=f=5000")
B(X / "fs877987.mp3", T["collapsed"] + .1, T["stopped2"] + .35, -19, .05, .4, 0, 6); B(X / "fs877949.mp3", T["collapsed"] + .1, T["stopped2"] + .35, -22, .05, .4, 0, 6)
B(CD / "steel-scrap.ogg", T["collapsed"] + .15, T["stopped2"] + .3, -24, .05, .4, 0, 6, "highpass=f=200"); B(LB / "crack/92b30f16.mp3", T["collapsed"] + .2, T["stopped2"], -27, .05, .3, 0, 3, "highpass=f=1500")
B(wind, TD, T["sixty"] + .1, -30, .2, .3, 70, 30, WF)
# safe: crowd, slides inflating, people coming off, a cheer on "survived"
B(X / "fs816120.mp3", T["sixty"] - .3, T["again"] + .1, -27, .4, .3, 40, 40); E(X / "fs700722.mp3", T["stopped2"] + .6, -17, 0, 2.5); E(LB / "steam/d25c1633.mp3", T["stopped2"] + .7, -24, 0, 1.6, "highpass=f=400", .6)
E(X / "fs845594.mp3", T["died"] - .1, -18, 2, 5, None, 1.2, .4)
# flying again: a jet flyby, wind, soft end
E(wh2, T["again"] - .2, -18); B(CD / "boeing-flyby-inspectorj.wav", T["again"], END, -22, .4, 1.0, 10, 8, "highpass=f=80"); B(wind, T["again"], END, -30, .3, 1.0, 80, 30, WF)

vo = ld(P / "voice/vo.wav", 0, None, "highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9"); vo = np.vstack([vo, np.zeros((max(0, N - len(vo)), 2))])[:N]
e = np.convolve(np.abs(vo).mean(1), np.ones(SR // 8) / (SR // 8), "same"); duck = np.clip(e / .03, 0, 1)[:, None]; sfx = bed * g(-5 * duck) + ev * g(-2.5 * duck); mix = vo * g(1) + sfx
mix = np.tanh(mix * 1.02) if abs(mix).max() > .98 else mix
def wr(f, a, norm):
    f.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11" if norm else "anull", "-ar", str(SR), str(f)], input=a.astype(np.float32).tobytes(), check=True)
wr(P / "audio/mix.wav", mix, True); wr(V / "sfx/sfx.wav", sfx, False)
for t in range(0, int(END), 4): s_ = slice(t * SR, (t + 4) * SR); print(f"{t:3d}s  voice {20 * np.log10(rms(vo[s_])):6.1f}  sfx {20 * np.log10(rms(sfx[s_])):6.1f}")
