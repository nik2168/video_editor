"""giant-light GROWTH Short sound: the long's growth-part cues (build/sfx/make-long.py), each time pushed through the Short's time map
(assets/beats-growth.js), plus Frozen Star from frame 0. Helpers and sources come from make-long.py itself (its top section, up to "# ---- beds").
Soft and low, no repeated ticks; the touch-the-glass cues are gone with that beat. Ducked under the narrator, mastered to -14 LUFS.
usage: .venv/bin/python build/sfx/make-growth.py
out: output/giant-light/growth/stems/giant-light-growth-{sfx,mix}.wav, sfx-cues-growth.json"""
import json, re, subprocess, tempfile
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
src = (HERE.with_name("make-long.py")).read_text().split("# ---- beds")[0].replace("Path(__file__)", "Path(_FILE)")
src = src.replace('TESLA = load(CL / "tesla-spark.wav")', "TESLA = None")   # only the long's later scenes use it, and the file has moved
ns = {"_FILE": str(HERE)}; exec(src, ns); globals().update(ns)   # load, db, env, fade, loop, pitch, put, hit, sweep, lib + the library sources
OUT = REPO / "output/giant-light/growth/stems"
SEG = json.loads(re.search(r"export const SEG = (.*?);\n", (ROOT / "assets/beats-growth.js").read_text()).group(1)); END = SEG[-1][1]
g = {s[4]: s for s in SEG}
def S(line, tl): a = g[line]; return a[0] + (tl - a[2]) / (a[3] - a[2]) * (a[1] - a[0])   # long time inside a line's window -> Short time
def st(line): return g[line][0]
ns["track"] = np.zeros((int(END * SR) + SR, 2), np.float32); log.clear()   # put() writes into the helpers' own track

SFX_SRC = REPO / "src/assets/sfx"; SFX_LONG = ROOT / "assets/sfx-long"
RUMBLE_LP = load(SFX_SRC / "rumble-distant.wav", af="lowpass=f=600"); AIR = load(SFX_SRC / "air-swell.wav"); SW = pitch(RUMBLE_LP, -12)
MUSIC = load(ROOT / "assets/music/frozen-star.mp3")
BREEZE = load(SFX_LONG / "Gentle_breeze_and_birds_singing.ogg"); TUNNEL = load(SFX_LONG / "WWS_TheStationTunnelOfTheTampereStation.ogg", ss=4, dur=20, af="lowpass=f=500")
NYC = load(SFX_LONG / "bsb-0608-street-and-roads.mp3", af="highpass=f=60")
# music: Frozen Star (Kevin MacLeod, CC BY 4.0) from the very first frame to the end (an even drone, so no offset is needed)
# no music bed (user 11-20, after hearing it at +4 and +1 dB): voice + SFX only
# hook: low space bed, then a soft whoosh into the street
sweep(RUM, 0, st("n2") + 0.3, -30, "space low bed (hook)", fi=0.3, fo=0.6, xf=0.5)
hit(pitch(WHOOSH_SOFT, -3), st("n2") - 0.3, -15, "soft whoosh: cut to the street", 0.05, 0.5)
# street: the same three city beds as the long
for a, db_, lab in ((BREEZE, -44, "city bed: breeze and birds"), (NYC, -3, "city bed: live street traffic (BigSoundBank 0608, CC0)"), (TUNNEL, -44, "distant city rumble")):
    sweep(a, st("n2"), st("n6") + 0.7, db_, lab, fi=0.6, fo=2.0, xf=1.0)
sweep(SW, S("n3", n(4) + 0.5), S("n3", n(4) + 9.5), -20, "growth swell (main)", fi=2.0, fo=2.0, xf=0.5)
hit(pitch(THUMP_SOFT, -8), S("n5", e(6) - 0.3), -10, "footfall", 0.005, 0.3)
# landmarks: thinning wind, low harbour water, slow swells
d_ = int((st("n12") - st("n6")) * SR); put(fade(loop(WIND, d_, xf=0.5) * env(d_, [(0, -18), (d_ / SR, -30)]), 1.0, 1.0), st("n6"), 0, "wind bed thinning, Liberty to space")
sweep(WATER, st("n6"), st("n8"), -30, "harbour water, very low", fi=1.0, fo=1.0, xf=0.4)
for line, a, b in (("n6", n(8) + 0.3, n(8) + 4.3), ("n8", n(10), n(10) + 5.0), ("n9", n(11) + 0.5, n(11) + 5.5), ("n12", n(14), n(14) + 2.4), ("n14", n(15) + 2.6, n(15) + 5.5)):
    sweep(SW, S(line, a), S(line, b), -22, "growth swell", fi=1.0, fo=1.0, xf=0.5)
sweep(AIR, S("n9", n(11) + 1.0), st("n10"), -18, "air hush (clouds)", fi=0.3, fo=0.3, xf=0.1)
COCK = pitch(load(SFX_LONG / "WWS_FSRTarpan233vancarinterior.ogg", af="lowpass=f=800"), -3)
sweep(COCK, st("n10"), st("n11"), -28, "cockpit hum", fi=0.15, fo=0.15, xf=0.5)
# jet: one real pass, loudest as the airliner crosses her face
JET_ALL = load(SFX_LONG / "WWS_SaabJ35DDraken8211passingtwotimes.ogg", af="lowpass=f=3000")
mono = JET_ALL.mean(1); w_ = int(0.5 * SR); env_ = np.sqrt(np.convolve(mono ** 2, np.ones(w_) / w_, "same")); first = int(np.argmax(env_ > 0.5 * env_.max())); pk = first + int(np.argmax(env_[first:first + int(8 * SR)]))
t_peak = S("n11", n(13) + 0.3 + 0.5 * (e(13) + 3.1 - n(13)))
put(fade(JET_ALL[max(0, pk - 3 * SR):pk + 3 * SR], 0.8, 0.8), t_peak - min(pk, 3 * SR) / SR, -10, "jet fly-by: one pass (Saab Draken, CC BY 4.0)")
# space: low rumble to the end, a soft whoosh as the station arrives
sweep(pitch(RUMBLE_LP, -18), st("n12") + 0.5, END, -24, "distant low rumble (space)", fi=2.0, fo=1.5, xf=0.5)
hit(pitch(WHOOSH_SOFT, -5), st("n13") - 0.2, -15, "soft whoosh: the station arrives", 0.1, 0.6)
track = ns["track"][:int(END * SR)]

# ---- narrator, ducking, master (as make-long.py)
vo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/voice-growth/vo.wav"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
voice = np.zeros_like(track); voice[:min(len(vo), len(track))] = vo[:len(track)]
lev = np.sqrt(np.convolve(voice.mean(1) ** 2, np.ones(1440) / 1440, "same")); act = np.clip((20 * np.log10(lev + 1e-6) + 45) / 15, 0, 1)
dk = np.zeros_like(act); a_, r_ = 1 - np.exp(-1 / (0.03 * SR)), 1 - np.exp(-1 / (0.35 * SR))
for i in range(1, len(act)): dk[i] = dk[i - 1] + ((a_ if act[i] > dk[i - 1] else r_) * (act[i] - dk[i - 1]))
sfx = track * db(SFX_GAIN - 3 * dk)[:, None]
OUT.mkdir(parents=True, exist_ok=True); tmp = Path(tempfile.mkdtemp())
def write(a, p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(p)], input=a.astype(np.float32).tobytes(), check=True)
write(sfx, OUT / "giant-light-growth-sfx.wav"); write(voice + sfx, tmp / "mix-raw.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp / "mix-raw.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
gain = -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "mix-raw.wav"), "-af", f"volume={gain}dB,alimiter=limit=0.85:level=false", "-c:a", "pcm_s24le", str(OUT / "giant-light-growth-mix.wav")], check=True)
on = dk > 0.8; vr = 20 * np.log10(np.sqrt(np.mean(voice[on] ** 2)) + 1e-9); sr_ = 20 * np.log10(np.sqrt(np.mean(sfx[on] ** 2)) + 1e-9)
print(f"master gain {gain:.1f} dB; sfx+music {vr - sr_:.1f} dB under the voice while speaking; END {END:.2f} s; {len(log)} cues")
(OUT / "sfx-cues-growth.json").write_text(json.dumps(log, indent=1))
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(OUT / "giant-light-growth-mix.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(re.findall(r"I:\s+-?[\d.]+ LUFS", m)[-1], re.findall(r"Peak:\s+-?[\d.]+ dBFS", m)[-1])
