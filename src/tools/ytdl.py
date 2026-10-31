"""Download YouTube videos for reference and feed the /progress pane.

usage: python3 src/tools/ytdl.py [-q 720] [-o reference_folder/story_refs] URL_OR_ID ...
Layout: <out>/<channel>/<date> <title> [id]/{video.mp4, thumbnail.jpg, video.info.json}
Progress goes to .progress/downloads.json (task-progress mod reads it).
"""
import argparse, json, re, subprocess
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("-q", type=int, default=720, help="max height")
ap.add_argument("-o", default="reference_folder/story_refs")
ap.add_argument("urls", nargs="+")
a = ap.parse_args()

STATE = Path(".progress/downloads.json")
STATE.parent.mkdir(exist_ok=True)
items = [{"name": u, "state": "queued", "pct": 0} for u in a.urls]


def save():
    STATE.write_text(json.dumps(items))


save()
for it, url in zip(items, a.urls):
    it["state"] = "downloading"
    save()
    url = url if "/" in url else f"https://youtu.be/{url}"
    p = subprocess.Popen(
        ["uvx", "yt-dlp", "--newline", "--no-warnings", "-f", f"bv*[height<={a.q}]+ba/b", "--merge-output-format", "mp4",
         "--write-info-json", "--write-thumbnail", "--convert-thumbnails", "jpg",
         "--progress-template", "download:PCT %(progress._percent_str)s", "--print", "before_dl:NAME %(channel)s / %(title)s",
         "-o", f"{a.o}/%(channel)s/%(upload_date)s %(title).70B [%(id)s]/video.%(ext)s", url],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        if line.startswith("NAME "):
            it["name"] = line[5:].strip()
        elif m := re.match(r"PCT\s+([\d.]+)%", line):
            # video + audio streams each run 0-100; keep the bar monotonic
            it["pct"] = max(it["pct"], float(m[1]) * 0.95)
        save()
    it["state"] = "done" if p.wait() == 0 else "failed"
    it["pct"] = 100 if it["state"] == "done" else it["pct"]
    save()
