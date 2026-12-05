#!/usr/bin/env python3
"""Delivery gate for videos/<slug>/<slug>.mp4. ffmpeg only, no Python deps.

    python3 src/tools/qa.py <slug|path.mp4>        # exit 1 when a FAIL is found
    python3 src/tools/qa.py --self-test            # builds a bad clip and checks that it fails

FAIL: loudness off -14 LUFS by more than 1, true peak above -1 dBTP, resolution under 1080 on the short side,
      black frames in the middle of the video (intended ones: videos/<slug>/config/qa.json {"allow_black": [[25, 27]]}).
WARN: Shorts outside 50-70 s, frozen picture >= 5 s, silence >= 3 s, assets but no CREDITS.md.
Writes a 4x4 contact sheet to videos/<slug>/iterations/qa-sheet.jpg. Rules: memory/rules-all.md.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def ff(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


def qa(mp4, folder):
    fails, warns = [], []
    cfg = folder / "config" / "qa.json" if folder else None
    allow_black = json.loads(cfg.read_text()).get("allow_black", []) if cfg and cfg.exists() else []
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(mp4)],
                                  capture_output=True, text=True, check=True).stdout)
    s = p["streams"][0]
    w, h, dur = s["width"], s["height"], float(p["format"]["duration"])
    num, den = map(int, s["r_frame_rate"].split("/"))
    fps, short = num / den, h > w
    print(f"{mp4}: {w}x{h} {fps:.2f} fps {dur:.1f} s ({'Short' if short else '16:9'})")
    if min(w, h) < 1080:
        fails.append(f"resolution {w}x{h} is under 1080")
    if short and not 50 <= dur <= 70:
        warns.append(f"Short is {dur:.1f} s; default target is 50 s - 1:10")

    # one decode pass for picture checks, one for audio
    pic = ff("-i", str(mp4), "-vf", "blackdetect=d=0.3:pix_th=0.03,freezedetect=n=0.003:d=5", "-an", "-f", "null", "-")
    for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", pic):
        a, b = float(a), float(b)
        if any(x <= a and b <= y for x, y in allow_black):
            warns.append(f"black frames {a:.1f}-{b:.1f} s (allowed in config/qa.json)")
        elif a > 0.5 and b < dur - 0.5:
            fails.append(f"black frames {a:.1f}-{b:.1f} s (if intended: config/qa.json {{\"allow_black\": [[{int(a)}, {int(b) + 1}]]}})")
    for a in re.findall(r"freeze_start: ([\d.]+)", pic):
        warns.append(f"picture frozen >= 5 s from {float(a):.1f} s")

    snd = ff("-i", str(mp4), "-vn", "-af", "ebur128=peak=true,silencedetect=n=-50dB:d=3", "-f", "null", "-")
    if "Summary:" not in snd:
        fails.append("no audio stream")
    else:
        summ = snd.rsplit("Summary:", 1)[1]
        lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
        peak = float(re.search(r"Peak:\s+(-?[\d.inf]+) dBFS", summ).group(1))
        print(f"  loudness {lufs:.1f} LUFS, true peak {peak:.1f} dBTP")
        if abs(lufs + 14) > 1:
            fails.append(f"loudness {lufs:.1f} LUFS (target -14 +/- 1): run src/tools/master-loudness.sh")
        if peak > -1:
            fails.append(f"true peak {peak:.1f} dBTP (max -1)")
        for a in re.findall(r"silence_start: ([\d.]+)", snd):
            warns.append(f"silence >= 3 s from {float(a):.1f} s")

    if folder:
        assets = folder / "assets"
        has_assets = assets.is_dir() and any(f.is_file() for f in assets.rglob("*"))
        if has_assets and not any(folder.rglob("CREDITS.md")):
            warns.append("assets/ has files but no CREDITS.md in the video folder")
        sheet = folder / "iterations" / "qa-sheet.jpg"
        sheet.parent.mkdir(exist_ok=True)
        ff("-y", "-i", str(mp4), "-vf", f"fps=16/{dur:.3f},scale=480:-2,tile=4x4", "-frames:v", "1", str(sheet))
        print(f"  contact sheet: {sheet}")

    for x in warns: print(f"  WARN {x}")
    for x in fails: print(f"  FAIL {x}")
    print("  QA " + ("FAILED" if fails else "passed"))
    return not fails


def self_test():
    with tempfile.TemporaryDirectory() as t:
        bad = Path(t) / "bad.mp4"  # 4 s: colour, 1 s black in the middle, quiet tone, 720p
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1280x720:d=4:r=30",
                        "-f", "lavfi", "-i", "sine=f=440:d=4", "-filter_complex",
                        "[0:v]drawbox=enable='between(t,1.5,2.5)':c=black:t=fill[v];[1:a]volume=-30dB[a]",
                        "-map", "[v]", "-map", "[a]", "-shortest", str(bad)], check=True)
        out = subprocess.run([sys.executable, __file__, str(bad)], capture_output=True, text=True).stdout
        assert "FAIL resolution" in out and "FAIL black frames" in out and "FAIL loudness" in out, out
    print("self-test ok")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--self-test":
        self_test(); sys.exit()
    arg = Path(sys.argv[1])
    if arg.suffix == ".mp4":
        mp4, folder = arg, None
    else:
        folder = ROOT / "videos" / arg.name
        mp4 = folder / f"{arg.name}.mp4"
    if not mp4.exists():
        sys.exit(f"no video at {mp4}")
    sys.exit(0 if qa(mp4, folder) else 1)
