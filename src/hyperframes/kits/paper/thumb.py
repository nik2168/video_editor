"""paper-mode thumbnail: the app icon in the middle, four black glyphs of its features around it, one condensed word.

    python3 src/hyperframes/kits/paper/thumb.py <slug> --icon <app-icon.png> --word "Finally." [--glyphs terminal,mouse,volume-2,moon] [--name thumbnail-1-paper]

Writes src/hyperframes/thumbnails/<slug>/<name>.html (edit it by hand to nudge) and output/<slug>/<name>.png (1280x720).
Glyph names are files in the kit's icons/ folder (Lucide); a path to an image works too. Layout rules: .claude/skills/paper-mode/packaging.md
"""
import argparse, re, shutil, subprocess
from pathlib import Path

KIT = Path(__file__).resolve().parent
REPO = KIT.parents[3]
ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("--icon", required=True); ap.add_argument("--word", required=True)
ap.add_argument("--glyphs", default="terminal,mouse,volume-2,moon"); ap.add_argument("--name", default="thumbnail-1-paper")  # naming: thumbnail-<n>-<name>.png
a = ap.parse_args()
T = REPO / "src/hyperframes/thumbnails" / a.slug
T.mkdir(parents=True, exist_ok=True)
shutil.copy(REPO / "src/assets/fonts/antonio-latin-700-normal.woff2", T / "antonio.woff2")
shutil.copy(a.icon, T / ("icon" + Path(a.icon).suffix))
shot = REPO / "src/hyperframes/thumbnails/fable-5-2-short/shot.cjs"   # the house puppeteer screenshot script
shutil.copy(shot, T / "shot.cjs")


def glyph(g):
    if "/" in g or "." in g:
        shutil.copy(g, T / Path(g).name); return f'<img src="{Path(g).name}">'
    svg = re.sub(r"<!--.*?-->", "", (KIT / "icons" / f"{g}.svg").read_text(), flags=re.S)
    return re.sub(r'\s(class|width|height)="[^"]*"', "", svg, count=3)


POS = ["left:150px;top:96px;transform:rotate(-14deg)", "right:214px;top:104px;transform:rotate(12deg)",
       "left:150px;top:330px;transform:rotate(9deg)", "right:112px;top:318px;transform:rotate(-10deg)"]
gl = "".join(f'<div class="g" style="{POS[i]}">{glyph(g)}</div>' for i, g in enumerate(a.glyphs.split(",")[:4]))
(T / f"{a.name}.html").write_text(f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(antonio.woff2);font-weight:700}}
*{{margin:0;box-sizing:border-box}}
body{{width:1280px;height:720px;overflow:hidden;background:#ebe4da;color:#272624}}
.icon{{position:absolute;left:490px;top:52px;width:300px;height:300px;border-radius:64px;box-shadow:0 14px 40px rgba(40,30,20,.18);object-fit:cover}}
.g{{position:absolute;width:128px;height:128px;color:#272624}} .g svg,.g img{{width:100%;height:100%}} .g svg{{stroke-width:2.4}}
.w{{position:absolute;left:0;right:0;top:430px;text-align:center;font:700 224px/1 A;letter-spacing:-.01em}}
</style></head><body>
<img class="icon" src="icon{Path(a.icon).suffix}">{gl}
<div class="w">{a.word}</div>
</body></html>
''')
out = REPO / "output" / a.slug / f"{a.name}.png"
out.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["node", "shot.cjs", str(out), f"{a.name}.html"], cwd=T, check=True)
print(out.relative_to(REPO))
