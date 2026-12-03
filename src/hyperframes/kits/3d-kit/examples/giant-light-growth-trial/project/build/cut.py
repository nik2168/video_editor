"""Re-cut: new voice -> time map -> frames (old captions inpainted + redrawn only where the text/timing is new, elapsed-time counter).
usage: .venv/bin/python build/cut.py plan | preview | final"""
import json, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = Path(__file__).resolve().parents[1]; R = P.parents[3]; W = P / "work"
OLD = R / "backup/giant-light-growth/giant-light-growth.mp4"; OUT = R / "videos/giant-light-growth-trial"
FONTS = P.parents[1] / "assets/fonts"; SR = 48000; TEMPO = 0.94; GAP = 0.36
# v2 (no space station): line -> old picture window, and the part of each take that is kept (take seconds; the cut snaps to the quietest point nearby)
WIN = {1: (4.25, 7.32), 2: (7.32, 9.9833), 3: (9.9833, 17.0833), 4: (17.0833, 20.165), 5: (22.7833, 27.7167), 6: (27.7167, 34.3), 7: (34.3, 41.9), 8: (41.9, 46.95), 9: (50.3333, 54.85), 10: (54.85, 61.0167), 11: (61.0167, 65.65), 12: (65.65, 69.2), 15: (77.2667, 78.72)}
KEEP = {1: (0, 2.45), 2: (2.68, None), 4: (0, 3.0), 8: (0, 5.0), 15: (0, 1.2)}
ORDER = list(WIN)
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
def words(f): return [(norm(w["text"]), w["offsets"]["from"] / 1000) for w in json.loads(f.read_text())["transcription"] if norm(w["text"])]
def trim(a):
    n = np.flatnonzero(np.abs(a) > 10 ** (-42 / 20)); return a[max(0, n[0] - 480):n[-1] + 1400], max(0, n[0] - 480) / SR

def quiet(a, t, sr):
    lo, hi = int((t - 0.22) * sr), int((t + 0.12) * sr); e = np.convolve(a[lo:hi] ** 2, np.ones(sr // 40), "same"); return (lo + int(e.argmin())) / sr
def voice():
    A, st, en, wd = {}, {}, {}, {}
    t = 0.05
    for i in ORDER:
        raw, sr = sf.read(W / f"parts/n{i}.wav", dtype="float32"); k0, k1 = KEEP.get(i, (0, None))
        k0 = quiet(raw, k0, sr) if k0 else 0; k1 = quiet(raw, k1, sr) if k1 else len(raw) / sr
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(W / f"parts/n{i}.wav"), "-af", f"atrim={k0}:{k1},asetpts=PTS-STARTPTS,atempo={TEMPO},loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        A[i], off = trim(np.frombuffer(r, np.float32).copy()); A[i][-480:] *= np.linspace(1, 0, 480)
        st[i] = t; en[i] = t + len(A[i]) / SR
        wd[i] = [(w, max(t, t + (x - k0) / TEMPO - off)) for w, x in words(W / f"parts/n{i}.json") if k0 - 0.1 <= x < k1 - 0.05]
        print(i, f"{st[i]:.2f}-{en[i]:.2f}", " ".join(w for w, _ in wd[i]))
        t = en[i] + (0.30 if i == 1 else 0.45 if i in (4, 8, 12) else GAP)
    total = en[15] + 1.5; buf = np.zeros(int(total * SR) + 1, np.float32)
    for i in A: p = int(st[i] * SR); buf[p:p + len(A[i])] += A[i]
    sf.write(W / "vo.wav", buf, SR); return total, st, en, wd

def cards_old():
    """real start time of every burned caption card, read off the frames (work/capf.txt, 30 fps OCR) -> [(first word, t)]"""
    run, out = [], []
    for l in (W / "capf.txt").read_text().splitlines():
        m = re.match(r"(\d+)\.png ?(.*)", l); x = re.sub(r"[^a-z0-9' ]", "", m[2].strip().lower()).replace("metres", "meters"); t = (int(m[1]) - 1) / 30
        if run and run[-1][1] == x: run[-1][2] = t
        else: run.append([t, x, t])
    for a, x, b in run:
        if x and b - a >= 0.1:
            x = {"olack": "black", "secona": "second", "the worla": "the world", "10000 times": "10000 times"}.get(x, x)
            if x in ("plack", "s") or (out and out[-1][1] == x): continue
            out.append((a, x))
    return [(x.split()[0], a) for a, x in out] + [("toys", 19.99)]
def plan():
    total, st, en, wd = voice(); old = sorted(cards_old(), key=lambda p: p[1]); seg, chk = [], []
    for j, i in enumerate(ORDER):
        o0, o1 = WIN[i]; n0 = 0 if j == 0 else st[i] - 0.10; n1 = st[ORDER[j + 1]] - 0.10 if j + 1 < len(ORDER) else total
        ow = [(w, t) for w, t in old if o0 - 0.02 <= t < o1 - 0.02]
        m = difflib.SequenceMatcher(None, [w for w, _ in ow], [w for w, _ in wd[i]]).get_matching_blocks()
        pairs = [] if i in (1, 15) else [(wd[i][b + k][1], ow[a + k][1]) for a, b, s in m for k in range(s)]
        pairs = [(n, o) for n, o in pairs if o > o0 + 0.3]; an = [(n0, o0)]
        for n, o in pairs:
            if n - an[-1][0] >= 0.8 and n1 - n > 0.4 and 0.74 < (o - an[-1][1]) / (n - an[-1][0]) < 1.36 and 0.6 < (o1 - o) / (n1 - n) < 1.5: an.append((n, o))
        if i == 4: an.append((wd[4][-1][1] - 0.02, 20.125))   # burned 'toys' card, held
        if i == 15: an.append((wd[15][2][1], 77.83))   # burned 'still growing' card
        an.append((n1, o1)); g = np.interp([p[0] for p in pairs], *zip(*an)) if pairs else []
        chk += [(i, o, x - o) for (n, o), x in zip(pairs, g)]; seg += [(x[0], y[0], x[1], y[1]) for x, y in zip(an, an[1:])]
    return total, st, en, wd, seg, chk

def new_captions(st, en, wd):
    D = {1: ["What if", "you grew", "100 metres", "every minute"]}; out = []
    for i, cs in D.items():
        k, ts = 0, []
        for c in cs: ts.append(max(wd[i][k][1], st[i])); k += len(c.split())
        assert k == len(wd[i]), (i, k, wd[i])
        out += [(t, (ts[j + 1] if j + 1 < len(ts) else en[i] + 0.15), c) for j, (t, c) in enumerate(zip(ts, cs))]
    return sorted(out)

def heights():
    ts, hs = [], []
    for l in (W / "hud.txt").read_text().splitlines():
        m = re.match(r"(\d+)\.png\s+([\d.,]+)\s*(km|kn|m)\b", l)
        if m:
            t = (int(m[1]) - 1) / 10; v = float(m[2].replace(",", "")) * (1000 if m[3] != "m" else 1)
            if t >= 4.6: ts.append(t); hs.append(v)
    hs = np.array(hs)   # the height never falls, so a misread above any of the next second's values (a dropped decimal point) is thrown out
    keep = np.array([v <= np.median(hs[k:k + 8]) * 1.01 and v >= np.median(hs[max(0, k - 7):k + 1]) * 0.99 for k, v in enumerate(hs)])
    return np.array(ts)[keep], np.maximum.accumulate(hs[keep])
def clock(h):
    s = max(0, h - 1.7) / 100 * 60   # she starts at 1.7 m
    if s < 59.5: return f"{round(s)} s"
    if s < 3600: return f"{max(1, int(s // 60))} min"
    if s < 86400: return f"{int(s // 3600)} h {int(s % 3600 // 60)} min"
    if s < 86400 * 365: return f"{int(s // 86400)} d {int(s % 86400 // 3600)} h"
    return f"{s / 86400 / 365:.1f} years"

F = {}
def text_layer(txt, size, weight, stroke, anchor_x, y, center):
    """(rgb, alpha, x0, y0) premade text sprite at full res"""
    k = (txt, size)
    if k in F: return F[k]
    f = ImageFont.truetype(str(FONTS / f"inter-latin-{weight}-normal.woff2"), size); ls = -0.5
    wpx = int(sum(f.getlength(c) + ls for c in txt)) + 40; im = Image.new("RGBA", (wpx, size * 2), (11, 13, 16, 0)); d = ImageDraw.Draw(im)
    w = f.getlength(txt)
    if stroke:
        d.text((20, 23 + 3), txt, font=f, fill=(11, 13, 16, 255), stroke_width=stroke, stroke_fill=(11, 13, 16, 255))
        d.text((20, 23), txt, font=f, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(11, 13, 16, 255))
        d.text((20, 23), txt, font=f, fill=(255, 255, 255, 255))
    else:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((20, 25), txt, font=f, fill=(0, 0, 0, 190)); im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), Image.new("RGBA", im.size, (0, 0, 0, 0)))
        ImageDraw.Draw(im).text((20, 23), txt, font=f, fill=(255, 255, 255, 255))
    x0 = int(anchor_x - w / 2 - 20) if center else anchor_x - 20
    a = np.asarray(im).astype(np.float32); F[k] = (a[..., :3], a[..., 3:] / 255, x0, y - 23); return F[k]
def paste(fr, s, op=1.0):
    rgb, al, x, y = s; h, w = al.shape[:2]; reg = fr[y:y + h, x:x + w].astype(np.float32); a = al * op
    fr[y:y + h, x:x + w] = reg * (1 - a) + rgb * a
rng = np.random.default_rng(7)
Y0, Y1 = 1326, 1424
def clean(fr, Y1=1404):
    """remove the burned caption: text is white-on-near-black, so rebuild the band columns that hold it from just above and just below"""
    band = fr[1340:1386, 200:800].max(axis=2); cols = np.flatnonzero((band > 235).sum(0) > 1)
    if not len(cols): return
    a, b = 200 + cols[0] - 22, 200 + cols[-1] + 23; h = Y1 - Y0
    top = fr[Y0 - 5:Y0, a:b].astype(np.float32).mean(0); bot = fr[Y1:Y1 + 3, a:b].astype(np.float32).mean(0); u = np.linspace(0, 1, h)[:, None, None]
    fill = top * (1 - u) + bot * u + rng.normal(0, 3.0, (h, b - a, 1))
    m = np.minimum(1, np.minimum(np.arange(b - a), np.arange(b - a)[::-1]) / 10)[None, :, None]
    fr[Y0:Y1, a:b] = np.clip(fr[Y0:Y1, a:b] * (1 - m) + fill * m, 0, 255)

def clean_label(fr):
    """the burned 'space station: 400 km' line under the height readout: gone for good, the counter takes its place"""
    y0, y1, x0, x1 = 298, 340, 34, 404; u = np.linspace(0, 1, y1 - y0)[:, None, None]
    top = fr[y0 - 3:y0, x0:x1].astype(np.float32).mean(0); bot = fr[y1:y1 + 3, x0:x1].astype(np.float32).mean(0); w = x1 - x0
    m = np.minimum(1, np.minimum(np.arange(w), np.arange(w)[::-1]) / 8)[None, :, None]; fill = top * (1 - u) + bot * u + rng.normal(0, 2.0, (y1 - y0, w, 1))
    fr[y0:y1, x0:x1] = np.clip(fr[y0:y1, x0:x1] * (1 - m) + fill * m, 0, 255)

def render(mode):
    total, st, en, wd, seg, chk = plan(); caps = new_captions(st, en, wd); ht, hv = heights()
    fps = 30 if mode == "preview" else 60; N = int(total * fps); hook = st[2] - 0.10; e15 = st[15] - 0.10
    need = []
    for k in range(N):
        t = (k + 0.5) / fps
        s = next((s for s in seg if s[0] <= t < s[1]), seg[-1])
        o = s[2] + (t - s[0]) / (s[1] - s[0]) * (s[3] - s[2]); need.append(min(max(0, int(o * 60 + 1e-6)), 4989))
    runs = []
    for k, f in enumerate(need):   # contiguous forward runs -> one decoder each
        if not runs or f < runs[-1][-1][1] or f - runs[-1][-1][1] > 90: runs.append([])
        runs[-1].append((k, f))
    pic = W / f"pic-{mode}.mp4"
    vf = ["-vf", "scale=540:960"] if mode == "preview" else []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(fps), "-i", "-", *vf, "-c:v", "libx264", "-preset", "medium" if mode == "final" else "veryfast", "-crf", "16" if mode == "final" else "22", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(pic)], stdin=subprocess.PIPE)
    sz = 1080 * 1920 * 3
    for run in runs:
        f0 = run[0][1]
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, f0 / 60 - 0.001):.4f}", "-i", str(OLD), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        cur, raw = f0 - 1, None
        for k, f in run:
            while cur < f:
                b = dec.stdout.read(sz)
                if len(b) < sz: break
                raw, cur = b, cur + 1
            fr = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).copy(); t = (k + 0.5) / fps; o = f / 60
            clean_label(fr)
            if t < hook:
                clean(fr)
                for a, b, c in caps:
                    if a <= t < b: paste(fr, text_layer(c, 62, 900, 5, 500, 1330, True))
            if o > 4.6:
                op = min(1, (o - 4.6) / 0.4); paste(fr, text_layer(clock(float(np.interp(o, ht, hv))), 44, 800, 0, 44, 300, False), op)
            enc.stdin.write(fr.tobytes())
            if k % 30 == 0: print(f"frame {k}/{N} {100 * k // N}%", flush=True)
        dec.kill()
    enc.stdin.close(); enc.wait(); print("done", pic)

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "plan":
        total, st, en, wd, seg, chk = plan(); print("total", round(total, 2))
        for s in seg: print(f"{s[0]:6.2f}-{s[1]:6.2f} <- {s[2]:6.2f}-{s[3]:6.2f} rate {(s[3]-s[2])/(s[1]-s[0]):.2f}")
        bad = [c for c in chk if abs(c[2]) > 0.15]; print(len(chk), "words; off by >0.15 s:", [(i, round(o, 2), round(float(d), 2)) for i, o, d in bad])
        ht, hv = heights(); print([(x, clock(float(np.interp(x, ht, hv)))) for x in (20, 29, 38, 47, 49, 58, 67.3, 72, 82)])
    else: render(m)
