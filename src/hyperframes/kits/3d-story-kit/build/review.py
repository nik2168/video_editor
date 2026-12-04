"""Contact sheet: one frame per shot (at 60% of the shot) from a joined cut, plus the anchor list in order.

  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/review.py <project> <video.mp4> <sheet.jpg> [until_seconds]
Read every tile against the anchor printed with the same number: the picture must show what that line says.
Long sheets are split into <sheet>.jpg, <sheet>-2.jpg, ... (40 tiles each) so each stays readable.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from project import timeline

video, out = sys.argv[1], Path(sys.argv[2])
until = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
ts, n = [], 0
for s in timeline()["sections"]:
    for sh in s["shots"]:
        t = s["start"] + sh["start"]
        if t >= until:
            break
        ts.append(t + sh["duration"] * 0.6)
        print(f"{n:2d} {t:6.2f} {sh['spec']['kind']:6} {sh['anchor'] or ''}")
        n += 1
tmp = Path(tempfile.mkdtemp())
for i, t in enumerate(ts):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf", "scale=576:324",
                    str(tmp / f"{i:03d}.jpg")], check=True)
cols, per = 5, 40
for page in range(0, len(ts), per):
    names = [tmp / f"{i:03d}.jpg" for i in range(page, min(page + per, len(ts)))]
    lst = tmp / f"page{page}.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in names))
    sheet = out if page == 0 else out.with_name(f"{out.stem}-{page // per + 1}{out.suffix}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-vf", f"tile={cols}x{-(-len(names) // cols)}", "-frames:v", "1", str(sheet)], check=True)
    print("sheet", sheet, f"tiles {page}-{page + len(names) - 1}")
