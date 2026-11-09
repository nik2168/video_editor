"""Find the CC BY (Kevin MacLeod / incompetech) track closest to a reference's music bed.

    python match-music.py <resid.wav> <video_seconds> <cache_dir> [title ...]

- <resid.wav> is the reference's music + SFX from analyze-ref.sh.
- With no titles, the candidates are synth/electronic tracks from incompetech's catalog with a calm/bright/uplifting
  feel and 0–130 bpm, capped at 14.
- Each candidate is scored by the RMS dB distance between its band balance and the reference bed's, plus a penalty
  for a beat stronger than 0.15. The best window of <video_seconds> is found in 2 s steps.
- It also prints the end-aligned offset (the track's natural ending under the end card) and its score.
Never use the reference's own music. Credit the pick in the upload kit: '"<Title>" by Kevin MacLeod (incompetech.com),
Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/'.
"""
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

import numpy as np
import scipy.io.wavfile as wf
import scipy.signal as ss

resid, DUR, CACHE = sys.argv[1], float(sys.argv[2]), sys.argv[3]
titles = sys.argv[4:]
os.makedirs(CACHE, exist_ok=True)
B = [(20, 80), (80, 250), (250, 1000), (1000, 4000), (4000, 11000)]

cat_path = os.path.join(CACHE, "pieces.json")
if not os.path.exists(cat_path):
    urllib.request.urlretrieve("https://incompetech.com/music/royalty-free/pieces.json", cat_path)
cat = json.load(open(cat_path))
if not titles:
    for p in cat:
        g = lambda k: (p.get(k) or "")
        feel, ins = g("feel"), g("instruments").lower()
        try:
            bpm = int(g("bpm") or 0)
        except ValueError:
            bpm = 0
        if ("synth" in ins or "electronic" in ins) and any(w in feel for w in ("Calming", "Bright", "Uplifting", "Relaxed")) \
                and not any(w in feel for w in ("Humorous", "Bouncy", "Dark", "Aggressive")) and bpm <= 130:
            titles.append(p["title"])
    titles = titles[:14]
files = {p["title"]: p["filename"] for p in cat}


def load(p, sr=24000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x / (np.abs(x).max() + 1e-9)


def prof(x, sr=24000):
    f, t, Z = ss.stft(x, sr, nperseg=2048, noverlap=2048 - 240)
    P = np.abs(Z) ** 2
    bands = np.array([P[(f >= a) & (f < b)].sum(0) for a, b in B])
    flux = np.maximum(0, np.diff(np.log1p(100 * np.abs(Z)), axis=1)).sum(0)
    return bands, flux, sr / 240


def feats(bands, flux, fps, i0, i1):
    e = bands[:, i0:i1].mean(1)
    db = 10 * np.log10(e / e.sum() + 1e-12)
    x = flux[i0:i1] - ss.medfilt(flux[i0:i1], 31)
    x = np.maximum(x, 0)
    x -= x.mean()
    ac = np.correlate(x, x, "full")[len(x) - 1 :]
    ac /= ac[0] + 1e-9
    lags = np.arange(int(fps * 60 / 180), int(fps * 60 / 60))
    return db, ac[lags].max()


rb, rf, fps = prof(load(resid))
rdb, rbeat = feats(rb, rf, fps, 0, rb.shape[1])
print("REF bands", np.round(rdb, 1), f"beat {rbeat:.2f}")
res = []
for t in titles:
    fn = files.get(t)
    if not fn:
        print("not in catalog:", t)
        continue
    mp3 = os.path.join(CACHE, fn)
    if not os.path.exists(mp3):
        url = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + urllib.parse.quote(fn)
        urllib.request.urlretrieve(url, mp3)
    b, fl, fps = prof(load(mp3))
    n, W = b.shape[1], int(DUR * fps)
    score = lambda s: (lambda d, bt: (np.sqrt(np.mean((d - rdb) ** 2)) + 3 * max(0, bt - 0.15), d, bt))(*feats(b, fl, fps, s, s + W))
    best = min(((score(s)[0], s) for s in range(0, max(1, n - W), int(2 * fps))), key=lambda z: z[0])
    end_s = max(0, n - W - int(0.8 * fps))  # leaves ~0.8 s of the track's own decay past the video end
    res.append((best[0], t, best[1] / fps, score(end_s)[0], end_s / fps, score(best[1])[1], score(best[1])[2]))
for d, t, off, de, eoff, db, bt in sorted(res):
    print(f"{t:28s} score {d:5.2f} @ {off:6.1f}s | end-aligned {de:5.2f} @ {eoff:6.1f}s | bands {np.round(db, 1)} beat {bt:.2f}")
