"""Look book: render one still of every graphic kind (film/gallery.json + this video's modes) to a labelled contact sheet.

  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/gallery.py <project> <sheet.jpg> [extra_specs.json]
Use it after changing kit cards/kinds, and on a new project to see the whole vocabulary before writing shots.
Kinds that need the video's own files (page, photo, trio, footage, memes) are not in the default gallery.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from project import KIT, PROJECT

out = Path(sys.argv[1])
specs = json.loads((KIT / "film/gallery.json").read_text())
if len(sys.argv) > 2:
    specs += json.loads(Path(sys.argv[2]).read_text())
tmp = Path(tempfile.mkdtemp())
tiles = []
for i, spec in enumerate(specs):
    at = spec.pop("at", spec["dur"] * 0.8)
    label = spec["kind"] + (" " + spec["mode"] if spec.get("mode") else "")
    spec.setdefault("tag", label)  # the kit's own corner tag names each tile (this ffmpeg has no drawtext)
    still = tmp / f"{i:02d}.jpg"
    subprocess.run(["node", str(KIT / "build/render.cjs"), str(PROJECT), "still", json.dumps(spec), str(still), str(at)],
                   check=True, stdout=subprocess.DEVNULL)
    tile = tmp / f"t{i:02d}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(still), "-vf", "scale=768:432", str(tile)], check=True)
    tiles.append(tile)
    print("rendered", label)
lst = tmp / "list.txt"
lst.write_text("".join(f"file '{t}'\n" for t in tiles))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                f"tile=4x{-(-len(tiles) // 4)}", "-frames:v", "1", str(out)], check=True)
print("sheet", out)
