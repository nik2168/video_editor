"""SFX rebuilt from the library (the old mix cannot be split cleanly), at the retimed moments; ducked, -14 LUFS. No music.
usage: .venv/bin/python build/sfx.py -> work/mix.wav, work/sfx.wav"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import cut
R = cut.R; SR = 48000; V = R / "src/hyperframes/videos"; S = R / "src/assets/sfx"
total, st, en, wd, seg, _ = cut.plan(); N = int(total * SR)
body = [s for s in seg if s[0] >= st[2] - 0.2]
def nt(o): s = next((s for s in body if s[2] <= o <= s[3]), body[-1]); return s[0] + (o - s[2]) / (s[3] - s[2]) * (s[1] - s[0])
src = (V / "time-freeze/build/sfx/make-long.py").read_text()
ns = {"np": np, "subprocess": subprocess, "SR": SR}; exec(src[src.index("def load("):src.index("track =")], ns)
load, loop, fade, pitch, db = (ns[k] for k in ("load", "loop", "fade", "pitch", "db"))
def norm(a): return a * (db(-20) / (np.sqrt((a ** 2).mean()) + 1e-9))   # every source to -20 dBFS RMS, so g below is comparable
tr = np.zeros((N, 2), np.float32); log = []
def put(a, t, g, lab):
    i = max(0, int(t * SR)); m = min(len(a), N - i); tr[i:i + m] += a[:m] * db(g); log.append((round(t, 2), g, lab))
def bed(a, t0, t1, g, lab, fi=0.8, fo=0.8): put(fade(loop(a, int((t1 - t0) * SR), 0.5), fi, fo), t0, g, lab)
CITY = norm(load(V / "time-freeze/assets/sfx-tf/cars-bridge.ogg", ss=5, dur=40, af="highpass=f=80,lowpass=f=6000"))
WIND = norm(load(V / "charkhi-dadri/assets/sfx-cd/pinewind-nicotep.mp3", ss=44, dur=34, af="highpass=f=120,lowpass=f=3000"))
MUFF = norm(load(V / "charkhi-dadri/assets/sfx-cd/pinewind-nicotep.mp3", ss=44, dur=34, af="highpass=f=60,lowpass=f=600"))
CABIN = norm(load(V / "charkhi-dadri/assets/sfx-cd/cabin-ticashfield.mp3", ss=2, dur=30, af="highpass=f=35,lowpass=f=1500"))
RUM = norm(load(S / "rumble-distant.wav", af="lowpass=f=600")); LOW = norm(pitch(RUM, -12))
WHO = norm(load(S / "whoosh-cinematic.mp3", af="lowpass=f=4500")); HIT = norm(load(S / "impact-bass-1.mp3", af="lowpass=f=300"))
AIR = norm(load(S / "air-swell.wav")); WAT = norm(load(next((R / "src/assets/sfx-library/water").glob("*.mp3")), af="lowpass=f=1500"))
hook2 = seg[0][1]; street = seg[2][0]
bed(WIND, 0, hook2, -14, "hook: air rushing past", 0.05, 0.5); bed(LOW, 0, street + 0.3, -12, "hook: low space bed", 0.3, 0.6)
put(fade(WHO, 0.05, 0.4), 0, -12, "hook whoosh"); put(fade(WHO, 0.05, 0.4), street - 0.25, -13, "whoosh to the street")
bed(CITY, street, nt(27.7) + 0.6, -10, "city traffic", 0.4, 1.8)
bed(np.roll(CITY, len(CITY) // 2, 0), street, nt(27.7) + 0.6, -12, "city traffic, second layer", 0.4, 1.8)
bed(LOW, nt(10.6), nt(17.0), -10, "growth swell", 2, 1.5)
put(fade(pitch(HIT, -4), 0.005, 0.3), nt(24.2), -10, "footfall")
bed(WIND, nt(27.7), nt(50.3), -16, "harbour wind", 1, 2); bed(WAT, nt(27.7), nt(41.9), -24, "harbour water", 1, 1)
for a, b in ((27.8, 30.5), (42, 49), (50.4, 54.6)): bed(LOW, nt(a), nt(b), -13, "growth swell", 1, 1)
put(fade(AIR, 0.3, 0.3), nt(51), -14, "cloud air"); bed(MUFF, nt(50.3), nt(54.85), -14, "inside the cloud", 0.8, 0.5)
bed(CABIN, nt(54.85), nt(61.02), -14, "cockpit", 0.15, 0.15)
J = norm(load(V / "charkhi-dadri/assets/sfx-cd/boeing-flyby-inspectorj.wav", af="lowpass=f=4000")); e = np.convolve((J ** 2).mean(1), np.ones(SR // 2), "same"); pk = int(e.argmax()); c = J[max(0, pk - 3 * SR):pk + 4 * SR]
jt = nt(62.1); t0 = jt - min(pk, 3 * SR) / SR; put(fade(c, 1.2, 2.0), t0, -11, "airliner pass")
bed(WIND, nt(61.02), nt(68.2), -18, "high thin air", 0.5, 2.5)
bed(LOW, nt(65.65), nt(69.7), -10, "growth swell to space", 1, 1); bed(LOW, nt(68.5), total, -14, "space rumble", 2, 1.2)
put(fade(WHO, 0.1, 0.5), nt(69.72) - 0.2, -13, "whoosh: the station"); bed(LOW, nt(77.23), total, -11, "growth swell", 1, 1)
vo, _ = cut.sf.read(cut.W / "vo.wav", dtype="float32"); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]; voice = np.stack([vo, vo], 1)
act = np.clip((20 * np.log10(np.sqrt(np.convolve(vo ** 2, np.ones(4800) / 4800, "same")) + 1e-6) + 45) / 15, 0, 1); act = np.convolve(act, np.ones(9600) / 9600, "same")
sfx = tr * db(1.5 - 3 * act)[:, None]
def w(a, p, g=0):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"volume={g}dB,alimiter=limit=0.85:level=false", "-c:a", "pcm_s24le", str(p)], input=a.astype(np.float32).tobytes(), check=True)
def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
w(sfx, cut.W / "sfx.wav"); w(voice + sfx, cut.W / "mix.wav"); g = -14 - lufs(cut.W / "mix.wav"); w(voice + sfx, cut.W / "mix.wav", g)
g += -14 - lufs(cut.W / "mix.wav"); w(voice + sfx, cut.W / "mix.wav", g)
on = act > 0.8; r = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
print("LUFS", lufs(cut.W / "mix.wav"), "voice over sfx dB overall", round(r(voice[on]) - r(sfx[on]), 1))
for i in st: a, b = int(st[i] * SR), int(en[i] * SR); print(i, "sfx under voice:", round(r(voice[a:b]) - r(sfx[a:b]), 1))
