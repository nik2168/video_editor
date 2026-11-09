"""Free stock video from the Pixabay API (Pixabay Content License: free to use, no attribution needed; we still log credits).

    .venv/bin/python src/tools/stock.py find "money printer" [n=8]      # list hits + save a numbered thumbnail sheet to look at
    .venv/bin/python src/tools/stock.py get <id> <out.mp4>              # download the largest file <= 1920 wide, log it in CREDITS.md

Key: PIXABAY_API_KEY_VIDEO in the repo .env.
"""
import json, os, sys, urllib.parse, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHEETS = Path(os.environ.get("TMPDIR", "/tmp")) / "stock-sheets"
# Pixabay answers 403 to the default Python-urllib user agent
_op = urllib.request.build_opener()
_op.addheaders = [("User-Agent", "Mozilla/5.0")]
urllib.request.install_opener(_op)


def key():
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("PIXABAY_API_KEY_VIDEO="):
            return line.split("=", 1)[1].strip().strip('"')
    sys.exit("PIXABAY_API_KEY_VIDEO missing in .env")


def api(**q):
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key(), "safesearch": "true", **q})
    return json.loads(urllib.request.urlopen(url, timeout=30).read())


def best(v):
    files = [f for f in v["videos"].values() if f.get("url") and f["width"] <= 1920]
    return max(files, key=lambda f: f["width"])


# real footage only: AI-generated / CGI clips never show up (user rule 2026-11-08; still eyeball the sheet)
FAKE = ("ai generated", "3d", "animation", "cartoon", "render", "cgi", "animated")


def find(query, n=8):
    hits = [v for v in api(q=query, per_page=50)["hits"] if not any(w in v["tags"].lower() for w in FAKE)][:n]
    for i, v in enumerate(hits):
        f = best(v)
        print(f"{i}  id={v['id']}  {v['duration']:>3}s  {f['width']}x{f['height']}  {v['tags']}")
    try:
        from PIL import Image, ImageDraw
        SHEETS.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for v in hits:
            p = SHEETS / f"{v['id']}.jpg"
            if not p.exists():
                urllib.request.urlretrieve(v["videos"]["tiny"]["thumbnail"], p)
            thumbs.append(Image.open(p).convert("RGB").resize((320, 180)))
        sheet = Image.new("RGB", (320 * 4, 180 * ((len(thumbs) + 3) // 4)))
        for i, t in enumerate(thumbs):
            ImageDraw.Draw(t).text((6, 4), f"{i} · {hits[i]['id']}", fill="yellow")
            sheet.paste(t, (320 * (i % 4), 180 * (i // 4)))
        out = SHEETS / (query.replace(" ", "-") + ".jpg")
        sheet.save(out, quality=80)
        print("sheet:", out)
    except ImportError:
        pass


def get(vid, out):
    v = api(id=vid)["hits"][0]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    # the CDN answers 400 to urllib now and then (2026-11-01); curl with a browser UA is reliable
    import subprocess
    subprocess.run(["curl", "-sfL", "-A", "Mozilla/5.0", "-o", str(out), best(v)["url"]], check=True)
    cred = out.parent / "CREDITS.md"
    if not cred.exists():
        cred.write_text("# Stock video (Pixabay Content License, free to use, no attribution required)\n")
    with cred.open("a") as f:
        f.write(f"- {out.name}: Pixabay {vid} by {v['user']} ({v['tags']}) {v['pageURL']}\n")
    print(out, f"{v['duration']}s")


if __name__ == "__main__":
    cmd, *a = sys.argv[1:] or ["-h"]
    if cmd == "find":
        find(a[0], int(a[1]) if len(a) > 1 else 8)
    elif cmd == "get":
        get(a[0], a[1])
    else:
        print(__doc__)
