"""Music bed: "Lightless Dawn" (tension) under s1-s5, faded to silence for the s5 A.I. reveal,
then "Voxel Revolution" lifts in at s6 (check yours). Both Kevin MacLeod (incompetech.com), CC BY 4.0.
Sections not built yet are skipped: with only s1 built (style test) it is Lightless Dawn throughout.
usage: python3 build/music.py   (after build/assemble.py has written build/sections.timeline.json)  ->  assets/music/bed-full.wav"""
import json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; KIT = ROOT.parents[1] / "kit/music"
rows = {r["id"]: r for r in json.loads((ROOT / "build/sections.timeline.json").read_text()) if r["duration"]}
total = sum(r["duration"] for r in rows.values())
out = ROOT / "assets/music/bed-full.wav"
a = f"[0]aloop=loop=-1:size=2e9,atrim=0:{total + 1:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-31:TP=-3:LRA=11,aresample=48000,afade=t=in:d=0.6"
if "s5-the-ai-part" in rows and "s6-check-yours" in rows:
    hush, turn = rows["s5-the-ai-part"]["start"], rows["s6-check-yours"]["start"]
    f = (f"{a},afade=t=out:st={hush - 0.2:.2f}:d=1.2[a];"
         f"[1]aloop=loop=-1:size=2e9,atrim=0:{total - turn + 1:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-30:TP=-3:LRA=11,aresample=48000,"
         f"afade=t=in:d=1.6,afade=t=out:st={total - turn - 2.6:.2f}:d=2.6,adelay={int((turn - 0.3) * 1000)}|{int((turn - 0.3) * 1000)}[b];"
         f"[a][b]amix=inputs=2:normalize=0:duration=longest,atrim=0:{total:.3f}")
    note = f"hush {hush:.1f} s · turn {turn:.1f} s"
else:
    f = f"{a},afade=t=out:st={total - 1.5:.2f}:d=1.5,atrim=0:{total:.3f}"
    note = "single track (partial build)"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(KIT / "lightless-dawn.mp3"), "-i", str(KIT / "voxel-revolution.mp3"),
                "-filter_complex", f, "-ac", "2", str(out)], check=True)
print(f"bed {total:.1f} s · {note}")
