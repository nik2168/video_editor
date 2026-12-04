"""Cut every shot of timeline.json to a 3840x2160 30 fps H.264 piece, then join them (silent; mux the mix after).

  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/cut.py <project> [--until S] [--only SECTION] [--name N] [--redo a-03,b-07]
    -> <iterations>/cut/<section>-<nn>.mp4 pieces + <iterations>/<name>-video.mp4
Graphics shots go through film/ (render.cjs, one browser); footage, quote clips and memes through ffmpeg.
Chrome (tags, captions, marks, datelines) over footage is rendered once as a transparent PNG and faded in.
"""
from __future__ import annotations

import argparse
import json
import subprocess

from project import CLIP_META, DELIVERY, ITER, KIT, PROJECT, FPS, source, timeline as load_timeline

OUT = ITER / "cut"
ENC = ["-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-an"]
FOOTAGE = {"cam", "stock", "apple", "event", "clip"}
CHROME = ("tag", "cap", "marks", "dateline")
FILL = "scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160,setsar=1"


EV_FILE = DELIVERY / "config/evidence.json"
EVIDENCE = json.loads(EV_FILE.read_text()) if EV_FILE.exists() else []


def progress(done, total, code="rendering"):
    print(f'@hf-progress {{"done":{done},"total":{total},"code":"{code}"}}', flush=True)


def run(*args):
    subprocess.run([str(a) for a in args], check=True)


def footage(spec, dur, out, chrome_png):
    frames = round(dur * FPS)
    push = spec.get("push", 0.035)
    crop = "crop={}:{}:{}:{},".format(*spec["crop"]) if spec.get("crop") else ""
    if spec.get("framed"):  # small archive or a settings window: a framed card on near-black
        base = f"{crop}scale=-2:1700:flags=lanczos,setsar=1,pad=3840:2160:(ow-iw)/2:(oh-ih)/2:color=0x0b0b0b"
    else:  # gentle push-in so held shots keep moving
        base = (f"{crop}{FILL},scale=w='trunc(3840*(1+{push}*t/{dur:.3f})/2)*2':h=-2:eval=frame:flags=bicubic,"
                f"crop=3840:2160")
    if spec.get("grade") == "thermal":
        base += ",format=yuv444p,pseudocolor=preset=inferno"
    graph = f"[0:v]fps=30,{base},tpad=stop_mode=clone:stop_duration=30,format=yuv420p[v]"
    ins = ["-ss", f"{spec.get('in', 0):.3f}", "-i", source(spec)]
    if chrome_png:
        ins += ["-loop", "1", "-i", chrome_png]
        graph += ";[1:v]format=rgba,fade=in:st=0.15:d=0.4:alpha=1[o];[v][o]overlay=format=auto[v2]"
    run("ffmpeg", "-hide_banner", "-v", "error", "-y", *ins, "-filter_complex", graph,
        "-map", "[v2]" if chrome_png else "[v]", "-frames:v", frames, *ENC, out)


def meme(spec, dur, out, bg_png, marks_png):
    frames = round(dur * FPS)
    src = ["-ss", f"{spec.get('in', 0):.3f}", "-i", source(spec)]
    if spec.get("place") == "full":
        graph = f"[0:v]fps=30,{FILL},tpad=stop_mode=clone:stop_duration=30[v]"
        ins = src
    else:
        h = round(2000 * spec.get("scale", 1)) // 2 * 2
        x = {"right": "W-w-60", "center": "(W-w)/2", "left": "60"}[spec.get("place", "right")]
        key = "chromakey=0x00ff00:0.16:0.06,despill=green," if spec.get("key") else ""
        ins = ["-loop", "1", "-i", bg_png, *src]
        graph = (f"[1:v]fps=30,format=yuva420p,{key}scale=-2:{h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=30[m];"
                 f"[0:v]format=yuv420p[b];[b][m]overlay=x={x}:y=H-h:format=auto[v]")
    if marks_png:
        ins += ["-loop", "1", "-i", marks_png]
        graph += f";[{ins.count('-i') - 1}:v]format=rgba,fade=in:st=0.2:d=0.35:alpha=1[o];[v][o]overlay=format=auto[w]"
    run("ffmpeg", "-hide_banner", "-v", "error", "-y", *ins, "-filter_complex", graph,
        "-map", "[w]" if marks_png else "[v]", "-frames:v", frames, *ENC, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", type=float, default=1e9)
    ap.add_argument("--only")
    ap.add_argument("--name", default="sample")
    ap.add_argument("--redo", default="", help="comma list of piece names (e.g. no-fan-00) to re-cut; others are reused")
    a = ap.parse_args()
    timeline = load_timeline()
    OUT.mkdir(parents=True, exist_ok=True)
    pieces, jobs, ff = [], [], []
    for section in timeline["sections"]:
        if a.only and section["id"] != a.only:
            continue
        for i, shot in enumerate(section["shots"]):
            t0 = section["start"] + shot["start"]
            if t0 >= a.until:
                break
            spec, dur = dict(shot["spec"]), shot["duration"]
            if spec["kind"] == "clip":
                spec.update(CLIP_META.get(spec["src"], {}))
            if spec["kind"] == "page":
                ev = next((e for e in EVIDENCE if e["file"].endswith("/" + spec["file"])), None)
                if ev is None and "rects" not in spec:
                    raise SystemExit(f"page {spec['file']}: no rects in config/evidence.json (run evidence.cjs)")
                if ev:
                    spec.setdefault("rects", ev["rects_device_px"]); spec.setdefault("size", ev.get("size_px", [4320, 2700]))
            name = OUT / f"{section['id']}-{i:02d}"
            pieces.append(name.with_suffix(".mp4"))
            if a.redo and name.name not in a.redo.split(","):
                continue
            spec["dur"] = dur
            chrome = {k: spec[k] for k in CHROME if k in spec}
            if spec["kind"] in FOOTAGE or spec["kind"] == "meme":
                bg = marks = None
                if spec["kind"] == "meme" and spec.get("place") != "full":
                    bg = name.with_suffix(".bg.png")
                    jobs.append({"spec": {"kind": "overlay", "bg": spec.get("bg", "light"), "dur": dur}, "out": str(bg), "at": 0})
                if chrome:
                    marks = name.with_suffix(".over.png")
                    jobs.append({"spec": {"kind": "overlay", "dur": dur, **chrome}, "out": str(marks), "at": 60})
                ff.append((spec, dur, name.with_suffix(".mp4"), bg, marks))
            else:
                jobs.append({"spec": spec, "out": str(name.with_suffix(".mp4"))})
    (OUT / "jobs.json").write_text(json.dumps(jobs, indent=1))
    total = len(jobs) + len(ff)
    if jobs:
        proc = subprocess.Popen(["node", str(KIT / "build/render.cjs"), str(PROJECT), "shots", str(OUT / "jobs.json")], stdout=subprocess.PIPE, text=True)
        n = 0
        for line in proc.stdout:
            print(line.rstrip(), flush=True)
            if line.startswith("shot "):
                n += 1
                progress(n, total)
        if proc.wait():
            raise SystemExit("render.cjs failed")
    for i, (spec, dur, out, bg, marks) in enumerate(ff):
        if spec["kind"] == "meme":
            meme(spec, dur, out, bg, marks)
        else:
            footage(spec, dur, out, marks)
        print("cut", out.name, flush=True)
        progress(len(jobs) + i + 1, total)
    missing = [p.name for p in pieces if not p.exists()]
    if missing:
        print(f"not joined: {len(missing)} pieces not cut yet (e.g. {missing[0]}); run without --redo once to cut them all")
        return
    lst = OUT / f"{a.name}.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in pieces))
    run("ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
        ITER / f"{a.name}-video.mp4")
    print("joined", len(pieces), "pieces")
    progress(total, total, "done")


if __name__ == "__main__":
    main()
