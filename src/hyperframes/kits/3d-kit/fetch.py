"""Batch asset download with retries: python3 -I fetch.py <outdir> <list.txt>   (lines: name.ext URL; # comments ok)
Wikimedia originals are throttled: upload.wikimedia.org/…/commons/a/ab/F.jpg is fetched as its 1280 px thumbnail."""
import re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def wiki(u, w=1280):
    m = re.fullmatch(r"(https://upload\.wikimedia\.org/wikipedia/commons/)(\w/\w\w/)([^/]+\.(?:jpe?g|png))", u, re.I)
    return f"{m[1]}thumb/{m[2]}{m[3]}/{w}px-{m[3]}" if m else u
def get(job):
    f, u = job
    for url in dict.fromkeys([wiki(u), u]):   # thumb first; the original when no such thumb exists (image smaller than 1280)
        for k in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 asset-fetch"}), timeout=40) as r: d = r.read()
                if d[:200].lstrip()[:1] == b"<" and not f.name.endswith((".svg", ".html")): raise ValueError("got a web page, not a file")
                f.write_bytes(d); return f"ok     {f.name} {len(d)//1024} KB"
            except Exception as e: err = e; time.sleep(2 * (k + 1))
    return f"FAILED {f.name} {err}"
def main(out, lst):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); jobs = []
    for l in Path(lst).read_text().splitlines():
        l = l.strip()
        if l and not l.startswith("#"):
            n, u = l.split(None, 1); assert n == Path(n).name and u.startswith("https://"), l; jobs.append((out / n, u))
    with ThreadPoolExecutor(3) as p: r = list(p.map(get, jobs))
    print("\n".join(r)); sys.exit(any(x.startswith("FAILED") for x in r))
if __name__ == "__main__":
    b = "https://upload.wikimedia.org/wikipedia/commons/"
    assert wiki(b + "a/ab/X.jpg") == b + "thumb/a/ab/X.jpg/1280px-X.jpg" and wiki("https://x.org/a.jpg") == "https://x.org/a.jpg"
    main(*sys.argv[1:3])
