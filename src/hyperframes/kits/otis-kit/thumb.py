"""Otis thumbnail: three layout families on our grid + glow backdrop. One 1280x720 page -> PNG (3840x2160).

    python3 src/hyperframes/kits/otis-kit/thumb.py <slug> --layout dock|hero|mark --hero <png> [--icons a.png b.png ...]
        [--text "one app. *free.*"] [--light] [--invert (a black logo on the dark page)] [--cursor] [--name thumbnail-1]

  dock  a glass dock of icons, the hero popped up in the middle, optional cursor clicking it      (an app among apps)
  hero  the hero icon centre, the other icons around it on dotted lines                          (one app replaces these)
  mark  one big object centre (an OS logo, a device), nothing else but an optional dock below    (broad OS / tips videos; no text needed)
Text: at most 4 words, one *accent* word. Leave it out when the object says it. Writes src/hyperframes/thumbnails/<slug>/<name>.html
(nudge by hand, re-run with the same name to re-shoot) and videos/<slug>/thumbnails/<name>.png.
"""
import argparse, glob, html, math, os, re, shutil, subprocess
from pathlib import Path

KIT = Path(__file__).resolve().parent
REPO = KIT.parents[3]
ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("--layout", choices=["dock", "hero", "mark"], default="dock")
ap.add_argument("--hero", required=True); ap.add_argument("--icons", nargs="*", default=[]); ap.add_argument("--text", default="")
ap.add_argument("--light", action="store_true"); ap.add_argument("--invert", action="store_true"); ap.add_argument("--cursor", action="store_true"); ap.add_argument("--name", default="thumbnail-1")
a = ap.parse_args()
T = REPO / "src/hyperframes/thumbnails" / a.slug; T.mkdir(parents=True, exist_ok=True)
OUT = REPO / "videos" / a.slug / "thumbnails"; OUT.mkdir(parents=True, exist_ok=True)
def take(p):                                                    # copy an asset next to the page, return its file name
    p = Path(p); shutil.copy(p, T / p.name); return html.escape(p.name)
for f in ("shot.cjs", "cursor-arrow.png"):
    shutil.copy(KIT / f, T / f)
shutil.copy(REPO / "src/assets/fonts/dm-sans-latin-700-normal.woff2", T / "dm700.woff2")
hero, icons = take(a.hero), [take(i) for i in a.icons]
words = a.text.split()
assert len(words) <= 4, "thumbnail text: at most 4 words"
text = re.sub(r"\*(.+?)\*", r"<b>\1</b>", html.escape(a.text))
ink, paper = ("#141210", "#ebe2d9") if a.light else ("#f6f2ec", "#0b0a09")
line = "rgba(20,18,16,.07)" if a.light else "rgba(235,226,217,.07)"
top = 150 if text else 0                                        # the art moves down when there is a headline
if a.layout == "dock":
    half = len(icons) // 2
    row = "".join(f'<img src="{i}">' for i in icons[:half]) + f'<img class="hero" src="{hero}">' + "".join(f'<img src="{i}">' for i in icons[half:])
    art = f'<div class="c" style="top:{top}px"><div class="dock">{row}</div></div>'
elif a.layout == "hero":
    n, cy = len(icons), 360 + top / 2
    sat = ""
    for k, i in enumerate(icons):                               # satellites left and right of the hero, joined by dotted curves
        side = -1 if k % 2 == 0 else 1; r = k // 2; rows = math.ceil(n / 2)
        x = 640 + side * (430 + 60 * (r % 2)); y = cy + (r - (rows - 1) / 2) * 190
        sat += (f'<path d="M640 {cy} C {640 + side * 200} {cy}, {x - side * 160} {y}, {x} {y}" fill="none" stroke="{ink}" stroke-opacity=".55" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round"/>'
                f'<image href="{i}" x="{x - 70}" y="{y - 70}" width="140" height="140" transform="rotate({side * (6 + 4 * r)} {x} {y})"/>')
    art = f'<svg class="c" viewBox="0 0 1280 720">{sat}</svg><img class="big" style="top:{cy - 170}px" src="{hero}">'
else:
    row = f'<div class="dock small">{"".join(f"<img src={chr(34)}{i}{chr(34)}>" for i in icons)}</div>' if icons else ""
    art = f'<img class="big mark" style="top:{80 + top / 2}px{";filter:invert(.93) drop-shadow(0 0 60px rgba(71,142,238,.55))" if a.invert else ""}" src="{hero}">' + (f'<div class="c" style="top:500px;bottom:20px">{row}</div>' if row else "")
cur = '<img class="cur" src="cursor-arrow.png">' if a.cursor else ""
(T / f"{a.name}.html").write_text(f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:DM;src:url(dm700.woff2);font-weight:700}}
html,body{{margin:0}}body{{width:1280px;height:720px;overflow:hidden;position:relative;font-family:DM,sans-serif;font-weight:700;color:{ink};
 background:radial-gradient(1000px 520px at 50% 108%,rgba(71,142,238,.85),rgba(71,142,238,.16) 55%,transparent 78%),
 linear-gradient({line} 1px,transparent 1px) 0 0/40px 40px,linear-gradient(90deg,{line} 1px,transparent 1px) 0 0/40px 40px,{paper}}}
.c{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}}
h1{{position:absolute;left:0;right:0;top:50px;margin:0;text-align:center;font-size:112px;letter-spacing:-.04em;line-height:1;text-transform:lowercase}}h1 b{{color:#478eee}}
.dock{{display:flex;gap:26px;align-items:flex-end;padding:26px 34px;border-radius:56px;background:linear-gradient(rgba(235,226,217,.22),rgba(235,226,217,.08));
 border:1.5px solid rgba(255,255,255,.3);box-shadow:0 40px 90px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.35)}}
.dock img{{width:150px;filter:drop-shadow(0 14px 18px rgba(0,0,0,.45))}}.dock img.hero{{width:236px;margin:0 6px -4px}}
.dock.small{{padding:14px 20px;border-radius:34px;gap:16px}}.dock.small img{{width:84px}}
.big{{position:absolute;left:470px;width:340px;filter:drop-shadow(0 40px 50px rgba(0,0,0,.5))}}.big.mark{{left:430px;width:420px}}
.cur{{position:absolute;left:672px;top:{525 + top * .0}px;width:96px;filter:drop-shadow(0 10px 14px rgba(0,0,0,.6))}}
</style><body>{f"<h1>{text}</h1>" if text else ""}{art}{cur}''')
npx = sorted(glob.glob(str(Path.home() / ".npm/_npx/*/node_modules/puppeteer-core")))
if not npx:
    raise SystemExit("puppeteer-core not found in ~/.npm/_npx (run any `npx hyperframes` command once)")
out = OUT / f"{a.name}.png"
subprocess.run(["node", "shot.cjs", str(out), f"{a.name}.html", "3"], cwd=T, check=True, env={**os.environ, "NODE_PATH": str(Path(npx[0]).parent)})
print(out.relative_to(REPO))
