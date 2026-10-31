"""Study reference videos, or QA our own render, against the story-mode pacing targets.

  .venv/bin/python .claude/skills/story-mode/study.py reference_folder/story_refs      # every */video.mp4 below it
  .venv/bin/python .claude/skills/story-mode/study.py --self output/<slug>/<slug>.mp4  # QA our render vs Fireship ranges
  options: --out DIR (default $TMPDIR/story-study)   --no-sheets

Per video: one ffmpeg pass (scene score of every frame, 1 fps stills, 4 fps 64x36 grey samples), then
  hard cuts/min  = frames with scene score >= 0.3 (and >= 0.15), 0.25 s apart
  changes/min    = 4 fps samples whose mean abs diff > 15/255, 0.5 s apart (catches animation, not just cuts)
  median shot, longest near-static run, and for refs the YouTube caption transcript + wpm (yt-dlp info.json URLs
  expire about 6 h after download; a stale one is skipped).
Contact sheets: 5x6 stills = 30 s per sheet, timestamped (sheets/<id>/NN.jpg). Videos run one at a time.
"""
import json, re, statistics as st, subprocess, sys, tempfile, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FIRESHIP = {"cuts": (8, 16), "changes": (20, 34), "median": (2, 4.5), "static": 7}  # measured 2026-10-24, refs/README.md


def captions(info, out):
    d = json.loads(info.read_text())
    src = (d.get("subtitles") or {}).get("en-US") or (d.get("subtitles") or {}).get("en") \
        or (d.get("automatic_captions") or {}).get("en-orig") or (d.get("automatic_captions") or {}).get("en") or []
    url = next((x["url"] for x in src if x.get("ext") == "json3"), None)
    if not url: return None
    try: j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
    except Exception as e: print("  captions skipped:", e); return None
    words = [(e.get("tStartMs", 0) + s.get("tOffsetMs", 0), s["utf8"].replace("\n", " ").strip())
             for e in j.get("events", []) for s in e.get("segs") or [] if s.get("utf8", "").strip()]
    lines, cur, t0 = [], [], None
    for t, w in words:
        t0 = t if t0 is None else t0; cur.append(w)
        if re.search(r"[.?!]$", w) or len(" ".join(cur)) > 160:
            lines.append(f"[{int(t0 / 60000):02d}:{t0 / 1000 % 60:04.1f}] {' '.join(cur)}"); cur, t0 = [], None
    if cur: lines.append(f"[{int(t0 / 60000):02d}:{t0 / 1000 % 60:04.1f}] {' '.join(cur)}")
    out.write_text("\n".join(lines) + "\n")
    n = sum(len(w.split()) for _, w in words)
    return round(n / ((words[-1][0] - words[0][0]) / 60000)) if len(words) > 1 else None


def analyse(video, vid, out, sheets):
    fr = out / "frames" / vid; fr.mkdir(parents=True, exist_ok=True)
    sc, gray = out / f"{vid}.scene.txt", out / f"{vid}.gray"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-threads", "4", "-i", str(video), "-an", "-filter_complex",
                    f"[0:v]split=3[a][b][c];[a]scale=256:-2,select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file={sc},nullsink;"
                    "[b]fps=1,scale=480:-2[bo];[c]fps=4,scale=64:36,format=gray[co]",
                    "-map", "[bo]", "-q:v", "4", str(fr / "%04d.jpg"), "-map", "[co]", "-f", "rawvideo", str(gray)], check=True)
    ts, ss, t = [], [], None
    for line in sc.read_text().splitlines():
        if m := re.search(r"pts_time:([\d.]+)", line): t = float(m.group(1))
        elif (m := re.search(r"scene_score=([\d.]+)", line)) and t is not None: ts.append(t); ss.append(float(m.group(1)))
    dur = ts[-1]
    def cuts(th):
        c, last = [], -1
        for t, s in zip(ts, ss):
            if s >= th and t - last > 0.25: c.append(t); last = t
        return c
    c3 = cuts(0.3)
    shots = [b - a for a, b in zip([0] + c3, c3 + [dur])]
    a = np.fromfile(gray, dtype=np.uint8).reshape(-1, 36, 64).astype(np.int16)
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
    ch, last = 0, -9
    for i, v in enumerate(d):
        if v > 15 and (i + 1) / 4 - last >= 0.5: ch += 1; last = (i + 1) / 4
    run = best = 0
    for v in d: run = run + 1 if v < 1.5 else 0; best = max(best, run)
    if sheets: sheet(fr, out / "sheets" / vid)
    return {"min": round(dur / 60, 2), "cuts": round(len(c3) / dur * 60, 1), "cuts015": round(len(cuts(0.15)) / dur * 60, 1),
            "changes": round(ch / dur * 60, 1), "median": round(st.median(shots), 2), "static": round(best / 4, 1)}


def sheet(fr, out, cols=5, rows=6, tw=384):
    out.mkdir(parents=True, exist_ok=True); th = tw * 9 // 16
    fs = sorted(fr.glob("*.jpg")); font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
    for k in range(0, len(fs), cols * rows):
        im = Image.new("RGB", (cols * (tw + 4), rows * (th + 4)), "white"); dr = ImageDraw.Draw(im)
        for j, f in enumerate(fs[k:k + cols * rows]):
            t = int(f.stem) - 1; x, y = (j % cols) * (tw + 4), (j // cols) * (th + 4)
            im.paste(Image.open(f).resize((tw, th)), (x, y))
            dr.rectangle([x, y, x + 62, y + 26], fill="black"); dr.text((x + 4, y + 2), f"{t // 60}:{t % 60:02d}", fill="yellow", font=font)
        im.save(out / f"{k // (cols * rows) + 1:02d}.jpg", quality=80)


def main(argv):
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path(tempfile.gettempdir()) / "story-study"
    sheets, self_mode = "--no-sheets" not in argv, "--self" in argv
    target = Path([a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--out")][0])
    vids = [target] if self_mode else sorted(target.rglob("video.mp4"))
    (out / "tx").mkdir(parents=True, exist_ok=True)
    print("id\tmin\twpm\tcuts/min(.3)\tcuts/min(.15)\tchanges/min\tmedian_shot\tlongest_static")
    for v in vids:
        vid = m.group(1) if (m := re.search(r"\[([^\]]+)\]", str(v.parent))) else v.stem
        info = v.with_name("video.info.json")
        wpm = captions(info, out / "tx" / f"{vid}.txt") if not self_mode and info.exists() else None
        r = analyse(v, vid, out, sheets)
        print(f"{vid}\t{r['min']}\t{wpm or '-'}\t{r['cuts']}\t{r['cuts015']}\t{r['changes']}\t{r['median']}\t{r['static']}")
        if self_mode:
            ok = lambda k: FIRESHIP[k][0] <= r[k] <= FIRESHIP[k][1]
            for k in ("cuts", "changes", "median"): print(f"  {k}: {r[k]} vs Fireship {FIRESHIP[k]} {'OK' if ok(k) else 'OUT'}")
            print(f"  longest static: {r['static']} s (keep <= {FIRESHIP['static']} s unless it is a moving screen recording)")
    print("sheets + transcripts:", out)


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
