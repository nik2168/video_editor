"""QA a rendered explainatory-motion video against the format targets in SKILL.md.

    .venv/bin/python .claude/skills/explainatory-motion/qa.py output/<slug>/<slug>.mp4 [src/hyperframes/videos/<slug>]

Picture: hard cuts/min, visual changes/min, the longest near-static run (Shorts <= 2.5 s, long-form <= 4 s).
Sound: integrated loudness (-14 +/- 0.5 LUFS), true peak (<= -1 dBTP), and every drop-down -> boost found in the sub band,
matched against the reveal cues in build/events.json (each reveal needs a drop that ends within 0.3 s of it).
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

mp4 = Path(sys.argv[1]); proj = Path(sys.argv[2]) if len(sys.argv) > 2 else None
probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(mp4)],
                                  capture_output=True, text=True).stdout)
w, h = probe["streams"][0]["width"], probe["streams"][0]["height"]
dur = float(probe["format"]["duration"])
short = h > w
FPS, SW = 10, 72
SH = round(SW * h / w)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", f"fps={FPS},scale={SW}:{SH},format=gray", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
cuts = int((d > 28).sum())
changes = int(((d > 6) & np.r_[True, d[:-1] <= 6]).sum())
still = d < 0.6
run = best = best_at = 0
for i, s in enumerate(still):
    run = run + 1 if s else 0
    if run > best: best, best_at = run, i
mins = dur / 60
limit = 2.5 if short else 4.0
print(f"{mp4.name}: {w}x{h}, {dur:.1f} s ({'Short' if short else 'long-form'})")
print(f"  picture: {cuts / mins:5.1f} hard cuts/min, {changes / mins:5.1f} visual changes/min, longest still {best / FPS:.1f} s "
      f"(ends {best_at / FPS:.1f} s) {'OK' if best / FPS <= limit else f'OVER {limit} s'}")

err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = err.rsplit("Summary:", 1)[1]
lufs = float(summ.split("I:")[1].split("LUFS")[0]); peak = float(summ.split("Peak:")[1].split("dBFS")[0])
print(f"  sound: {lufs:.1f} LUFS {'OK' if abs(lufs + 14) <= 0.5 else 'OFF TARGET'}, true peak {peak:.1f} dBTP {'OK' if peak <= -1 else 'TOO HOT'}")

SR = 8000
pcm = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                   capture_output=True, check=True).stdout, np.float32)
hop = SR // 10
n = len(pcm) // hop
f = np.fft.rfftfreq(hop, 1 / SR)
sub = np.array([10 * np.log10((np.abs(np.fft.rfft(pcm[k * hop:(k + 1) * hop] * np.hanning(hop))) ** 2)[(f >= 20) & (f < 90)].sum() + 1e-12) for k in range(n)])
ref = np.median(sub)
low = sub < ref - 18
drops, k = [], 0
while k < n:
    if low[k]:
        j = k
        while j < n and low[j]: j += 1
        if j - k >= 3:
            back = sub[j:j + 6].max() if j < n else -999
            drops.append((k / 10, j / 10, back >= ref - 3))
        k = j
    else:
        k += 1
print(f"  bed: {len(drops)} drop-downs: " + ", ".join(f"{a:.1f}-{b:.1f}s{'->boost' if bo else ''}" for a, b, bo in drops))
if proj:
    ev = json.loads((Path(proj) / "build/events.json").read_text())["events"]
    for r in (e for e in ev if e["type"] == "reveal"):
        hit = [x for x in drops if abs(x[1] - r["t"]) <= 0.3 and x[2]]
        print(f"  reveal at {r['t']:.2f} s: {'drop -> boost OK' if hit else 'NO DROP/BOOST FOUND'}")
    # voice steadiness: the voice inside the mix must track its own stem. A boom that pumps the master pulls the
    # 1-4 kHz voice band down against the stem (google-geothermal v1: -3..-6 dB at every reveal/slam/zap).
    stem = Path(proj) / "build/stems/voice.wav"
    if stem.exists():
        from scipy.signal import butter, sosfilt
        vo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(stem), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                          capture_output=True, check=True).stdout, np.float32)
        mx = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                          capture_output=True, check=True).stdout, np.float32)
        m = min(len(vo), len(mx)); sos = butter(4, [1000, 4000], btype="band", fs=16000, output="sos")
        hp_ = 4800                                       # 0.3 s windows
        def env(x):
            x = sosfilt(sos, x[:m]); q = len(x) // hp_
            return 10 * np.log10((x[:q * hp_].reshape(q, hp_) ** 2).mean(1) + 1e-12)
        ev_, em_ = env(vo), env(mx)
        talk = ev_ > ev_.max() - 30
        diff = em_[talk] - ev_[talk]
        dips = np.where(talk)[0][diff < np.median(diff) - 1.5]
        print(f"  voice steadiness: {len(dips)} windows > 1.5 dB under the voice's own level "
              f"{'OK' if len(dips) <= 2 else 'PUMPING at ' + ', '.join(f'{i * 0.3:.1f}s' for i in dips[:12])}")
