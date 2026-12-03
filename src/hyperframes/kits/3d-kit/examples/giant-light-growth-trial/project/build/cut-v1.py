"""Re-cut: new voice -> time map -> frames (old captions inpainted + redrawn only where the text/timing is new, elapsed-time counter).
usage: .venv/bin/python build/cut.py plan | preview | final"""
import json, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = Path(__file__).resolve().parents[1]; R = P.parents[3]; W = P / "work"
OLD = R / "backup/giant-light-growth/giant-light-growth.mp4"; OUT = R / "videos/giant-light-growth-trial"
FONTS = P.parents[1] / "assets/fonts"; SR = 48000; TEMPO = 0.94; GAP = 0.36
# old line start = the old shot cut
CUT = {2: 4.25, 3: 9.9833, 4: 17.0833, 5: 22.7833, 6: 27.7167, 7: 34.3, 8: 41.9, 9: 50.3333, 10: 54.85, 11: 61.0167, 12: 65.65, 13: 69.7167, 15: 77.2333}
OLDEND = 83.18
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
def words(f): return [(norm(w["text"]), w["offsets"]["from"] / 1000) for w in json.loads(f.read_text())["transcription"] if norm(w["text"])]
def trim(a):
    n = np.flatnonzero(np.abs(a) > 10 ** (-42 / 20)); return a[max(0, n[0] - 480):n[-1] + 1400], max(0, n[0] - 480) / SR

def voice():
    """-> total, starts{line}, ends{line}, words{line: [(w, new_t)]}; writes work/vo.wav"""
    A, off, st, en, wd = {}, {}, {}, {}, {}
    for i in range(1, 16):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(W / f"parts/n{i}.wav"), "-af", f"atempo={TEMPO},loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        A[i], off[i] = trim(np.frombuffer(r, np.float32))
    t = 0.12
    for i in range(1, 16):
        st[i] = t; en[i] = t + len(A[i]) / SR
        wd[i] = [(w, max(st[i], st[i] + x / TEMPO - off[i])) for w, x in words(W / f"parts/n{i}.json")]
        t = en[i] + (GAP if i != 13 else 0.45)
    total = en[15] + 1.0
    buf = np.zeros(int(total * SR) + 1, np.float32)
    for i in A: s = int(st[i] * SR); buf[s:s + len(A[i])] += A[i]
    sf.write(W / "vo.wav", buf, SR); return total, st, en, wd

def plan():
    total, st, en, wd = voice(); old = words(W / "old.json")
    ks = sorted(CUT); anchors, chk = {}, []
    for j, i in enumerate(ks):
        o0, o1 = CUT[i], (CUT[ks[j + 1]] if j + 1 < len(ks) else OLDEND)
        n0, n1 = st[i] - 0.10, (st[ks[j + 1]] - 0.10 if j + 1 < len(ks) else total)
        ow = [(w, t) for w, t in old if o0 - 0.3 <= t < o1 - 0.3]
        m = difflib.SequenceMatcher(None, [w for w, _ in ow], [w for w, _ in wd[i]]).get_matching_blocks()
        pairs = [(wd[i][b + k][1], ow[a + k][1]) for a, b, s in m for k in range(s)]
        pairs = [(n, o) for n, o in pairs if o > o0 + 0.5 and o < o1 - 0.2]
        if i == 13: pairs = [p for p in pairs if p[1] < 75.4]
        an = [(n0, o0)]
        for n, o in pairs:
            if n - an[-1][0] >= 1.1 and n1 - n > (0.8 if i != 15 else 0.4) and 0.74 < (o - an[-1][1]) / (n - an[-1][0]) < (1.36 if i != 15 else 2.1) and (i in (13, 15) or 0.6 < (o1 - o) / (n1 - n) < 1.5): an.append((n, o))
        if i == 15: o1 = min(o1, an[-1][1] + (n1 - an[-1][0]) * 1.0)
        anchors[i] = an + [(n1, o1)]
        f = np.interp([p[0] for p in pairs], *zip(*anchors[i])) if pairs else []
        for (n, o), g in zip(pairs, f): chk.append((i, o, g - o))
    hk = [x for w, x in wd[1] if w == "how"][0]
    anchors[1] = None; seg = [(0, hk, 66.35, 69.65), (hk, st[2] - 0.10, 0.05, 4.2)]
    for i in ks:
        a = anchors[i]; seg += [(*p, *q) for p, q in [((x[0], y[0]), (x[1], y[1])) for x, y in zip(a, a[1:])]]
    return total, st, en, wd, seg, chk


def new_captions(st, en, wd):
    D = {1: ["What if", "you grew", "100 metres", "every minute", "How long", "before", "the space", "station", "goes around", "your waist"], 14: ["It took", "you less", "than five", "days"]}
    out = []
    for i, cs in D.items():
        k, ts = 0, []
        for c in cs: ts.append(max(wd[i][k][1], st[i])); k += len(c.split())
        assert k == len(wd[i]), (i, k, wd[i])
        out += [(t, (ts[j + 1] if j + 1 < len(ts) else en[i] + 0.15), c) for j, (t, c) in enumerate(zip(ts, cs))]
    w = {x: t for x, t in wd[13]}   # end of line 13, retimed past its burned captions
    out += [(w["700"], w["tall"], "700 kilometres"), (w["tall"], en[13] + 0.2, "tall")]
    return sorted(out), w["700"]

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

def render(mode):
    total, st, en, wd, seg, chk = plan(); caps, re13 = new_captions(st, en, wd); ht, hv = heights()
    fps = 30 if mode == "preview" else 60; N = int(total * fps); hook = st[2] - 0.10; e14 = st[15] - 0.10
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
            if t < hook or re13 <= t < e14:
                clean(fr, 1404 if t < hook else 1396)
                for a, b, c in caps:
                    if a <= t < b: paste(fr, text_layer(c, 62, 900, 5, 500, 1330, True))
            if o > 4.6 and t >= hook:   # no counter in the hook: it would give the answer away
                op = min(1, (o - 4.6) / 0.4); paste(fr, text_layer(clock(float(np.interp(o, ht, hv))), 44, 800, 0, 44, 348, False), op)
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
