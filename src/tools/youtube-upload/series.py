"""Keep a video series on the channel connected: SEO titles, a shared "series" block in every
description (playlist links + episode links), series tags, and the playlists in order.

Everything comes from series/<name>.json. Re-running is safe: the block is replaced, not
added again, and playlist items are only added or moved. Privacy/schedule are never touched.

  make series                 # dry run: what would change
  make series APPLY=1         # do it (creates the playlists on the first run)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yt

HEADER = "📚 System Design series"
PL_URL = "https://www.youtube.com/playlist?list={}"


def with_block(desc: str, block: str, hashtag: str = "#systemdesign") -> str:
    """desc with the series block in place of the old one (HEADER up to the next blank
    line), or just before the trailing hashtag paragraph, or at the end."""
    paras = [p for p in desc.strip().split("\n\n") if not p.lstrip().startswith(HEADER)]
    if hashtag.lower() not in desc.lower():
        paras.append(hashtag)
    at = len(paras) - 1 if paras and paras[-1].lstrip().startswith("#") else len(paras)
    paras.insert(at, block)
    return "\n\n".join(paras)


def selftest() -> None:
    b = f"{HEADER}\nFull course: x"
    once = with_block("Intro.\n\n#shorts #systemdesign", b)
    assert once == f"Intro.\n\n{b}\n\n#shorts #systemdesign", once
    assert with_block(once, b) == once                       # idempotent
    assert with_block("Intro.", b) == f"Intro.\n\n{b}\n\n#systemdesign"
    print("ok")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", nargs="?", default="system-design", help="series/<name>.json")
    ap.add_argument("--apply", action="store_true", help="send the changes (default: dry run)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    path = Path(__file__).parent / "series" / f"{args.name}.json"
    spec = json.loads(path.read_text())
    pls = spec["playlists"]

    # Playlists first, so the description links carry real ids.
    if args.apply:
        for key in pls:  # ids for both before either description is formatted
            pls[key]["id"] = pls[key]["id"] or yt.ensure_playlist(pls[key]["title"], "", playlist_id="")
        urls = {f"{k}_url": PL_URL.format(p["id"]) for k, p in pls.items()}
        for key, p in pls.items():
            yt.ensure_playlist(p["title"], yt.safe_text(p["description"].format(**urls)), playlist_id=p["id"])
            print(f"playlist  {p['title']}  {PL_URL.format(p['id'])}")
        path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    urls = {f"{k}_url": PL_URL.format(p["id"] or f"<{k.upper()}>") for k, p in pls.items()}

    eps = sorted((v for v in spec["videos"] if v.get("ep")), key=lambda v: v["ep"])
    block = "\n".join([HEADER, f"Full course (in order): {urls['course_url']}",
                       f"60-second Shorts: {urls['shorts_url']}"]
                      + [f"Ep {v['ep']} {v['label']}: https://youtu.be/{v['id']}" for v in eps])

    remote = {v["id"]: v for v in yt.channel_videos(100, fresh=True)}
    for v in spec["videos"]:
        cur = remote.get(v["id"])
        if not cur:
            sys.exit(f"{v['id']} isn't on the channel")
        extra = spec["tags"] + (spec["long_tags"] if v.get("ep") else [])
        tags = yt.fit_tags(cur["tags"] + [t for t in extra if t not in cur["tags"]])
        desc = with_block(cur["description"], block)
        assert len(v["title"]) <= yt.TITLE_MAX and len(desc) <= yt.DESC_MAX, v["id"]
        print(f"\n== {v['id']} ({cur['privacy']})\n  title  {cur['title']}\n      -> {v['title']}")
        print(f"  tags   +{sorted(set(tags) - set(cur['tags']))} -{sorted(set(cur['tags']) - set(tags))}")
        if args.apply:
            yt.edit_snippet(v["id"], title=v["title"], description=desc, tags=tags)
            print("  updated")

    if args.apply:
        for key, p in pls.items():
            ids = [v["id"] for v in spec["videos"] if v["playlist"] == key]
            for line in yt.set_playlist_items(p["id"], ids) or ["already in order"]:
                print(f"  {key}: {line}")
    else:
        print(f"\nseries block:\n{block}\n\nDry run. Add APPLY=1 to send.")


if __name__ == "__main__":
    try:
        main()
    except yt.YTError as e:
        sys.exit(f"error: {e}")
