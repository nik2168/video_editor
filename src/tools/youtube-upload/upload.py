"""Upload a finished video from output/<slug>/ to YouTube as private or scheduled.

Reads the upload kit (output/<slug>/<slug>.upload.txt) so nothing is typed twice:
title, description with chapters, tags, thumbnail, playlist, synthetic-media flag.
It never publishes on its own: by default the video is scheduled for the next 7:30 PM local
(config.json defaultPublishTime; tomorrow if that's under 30 min away), --publish-at picks another
time, --private keeps it private
and the script prints the Studio steps the API can't do (pin comment, A/B thumbnails,
Shorts related video, end screen). The playground's Uploads tab does the same with a UI.

  make upload SLUG=rate-limiter-core-short DRY=1            # preview only
  make upload SLUG=rate-limiter-core-short LONG=rate-limiter-explained
  make fill   SLUG=rate-limiter-core-short                  # fill in a video you dragged into Studio
  make comment SLUG=rate-limiter-core-short                 # once public
  make upload SLUG=cache-reset-short TO=yt,fb,ig            # also Facebook + Instagram (meta.py)

One-time setup: src/tools/youtube-upload/README.md
"""

from __future__ import annotations

import argparse
import sys

import meta
import yt


def long_url(arg: str | None) -> str | None:
    """--long takes a URL or the slug of a video this tool already uploaded."""
    if not arg:
        return None
    if arg.startswith("http"):
        return arg
    rec = yt.record_of(arg)
    if not rec:
        sys.exit(f"--long {arg}: output/{arg}/youtube.json doesn't exist yet. Pass the video's URL instead.")
    return rec["url"]


def pick_thumb(v: dict, choice: str | None) -> str | None:
    thumbs = v["thumbnails"]
    if not choice:
        return next((t for t in thumbs if t.startswith("thumbnail-1")), thumbs[0] if thumbs else None)
    hit = next((t for t in thumbs if t.startswith(f"thumbnail-{choice}-") or t == f"thumbnail-{choice}.png"), None)
    if not hit:
        sys.exit(f"--thumb {choice}: no thumbnail-{choice}-*.png in output/{v['slug']}")
    return hit


def find_draft(slug: str) -> str:
    """The newest upload on the channel titled like the file (Studio's default title)."""
    hits = [c for c in yt.channel_videos(limit=25, fresh=True) if c["title"].strip().lower() == slug.lower()]
    if len(hits) == 1:
        return hits[0]["id"]
    print(f"Couldn't tell which video to fill ({len(hits)} titled '{slug}'). Latest uploads:")
    for c in yt.channel_videos(limit=5):
        print(f"  {c['id']}  {c['privacy']:<9} {c['title']}")
    sys.exit("Pass --video-id <id>.")


def checklist(v: dict, f: dict, record: dict | None) -> None:
    print("\nStill to do in YouTube Studio" + (f" ({record['studio']})" if record else "") + ":")
    steps = []
    if f["comment"]:
        steps.append(f"once public, post + pin the comment: make comment SLUG={v['slug']}")
    others = [t for t in v["thumbnails"] if t != f["thumbnail"]]
    if others and not v["portrait"]:
        steps.append("Thumbnail → Test & compare with: " + ", ".join(others))
    if v["related"]:
        steps.append("Shorts related video: " + v["related"].splitlines()[0])
    if not v["portrait"]:
        steps.append("end screen: subscribe + next video in the playlist")
    steps.append("watch it once, then " + ("check the schedule" if f["publishAt"] else "set it to Public"))
    for i, s in enumerate(steps, 1):
        print(f"  {i}. {s}")
    for w in (record or {}).get("warnings", []):
        print(f"  ! {w}")
    if v["notes"]:
        print("\nNotes from the kit (not sent to YouTube):")
        for line in v["notes"].splitlines():
            print(f"  {line}")


def social(v: dict, title: str, description: str, args, publish_at: str | None) -> None:
    """Facebook + Instagram for --to fb,ig. Facebook follows the YouTube schedule; Instagram posts now."""
    cap = meta.caption(title, description, v["tags"])
    picks = {"facebook": args.fb or ("scheduled" if publish_at else "private"), "instagram": args.ig}
    if not v["portrait"]:
        print("instagram  skipped: 16:9 (Instagram gets Shorts only)")
        picks.pop("instagram")
    for platform in [p for p in picks if {"facebook": "fb", "instagram": "ig"}[p] in args.to]:
        try:
            f = meta.check_fields(platform, {"caption": cap, "privacy": picks[platform], "publishAt": publish_at,
                                             "title": title, "thumbnail": pick_thumb(v, args.thumb)})
        except yt.YTError as e:
            sys.exit(f"{platform}: {e}")
        kind = "reel" if platform == "instagram" or meta.is_reel(v) else "video"
        print(f"{platform:<10} {kind}, {f['privacy']}" + (f" at {f['publishAt']}" if f["publishAt"] else ""))
        if args.dry_run:
            continue
        try:
            rec = (meta.publish_fb if platform == "facebook" else meta.publish_ig)(
                v["slug"], f, lambda stage, p=None: print(f"  {stage}…") if p in (None, 0.0) else None, force=args.force)
        except yt.YTError as e:
            sys.exit(f"{platform}: {e}")
        print(f"  {rec['state']}: {rec.get('url') or '(held: go live from the Uploads tab)'}")
        for w in rec.get("warnings", []):
            print(f"  ! {w}")
    if args.dry_run:
        print("caption ----------------------------------------------")
        print(cap)


def main() -> None:
    if len(sys.argv) > 2 and sys.argv[1] == "comment":
        try:
            yt.credentials(interactive=True)
            rec = yt.post_comment(sys.argv[2])
        except yt.YTError as e:
            sys.exit(str(e))
        print(f"commented on {rec['url']}. Now pin it: Studio → Comments → ⋮ → Pin.")
        return

    fill = len(sys.argv) > 1 and sys.argv[1] == "fill"
    argv = sys.argv[2:] if fill else sys.argv[1:]
    ap = argparse.ArgumentParser(prog="upload.py" + (" fill" if fill else ""),
                                 description="Fill in a video already on the channel." if fill
                                 else "Upload output/<slug> to YouTube as private or scheduled.")
    ap.add_argument("slug", help="folder name under output/")
    ap.add_argument("--title", type=int, default=1, help="which title option from the kit (default 1)")
    ap.add_argument("--thumb", help="thumbnail number (thumbnail-N-*.png); default 1")
    ap.add_argument("--publish-at", help="schedule, e.g. 2026-10-06T18:30 (local time); default: next 7:30 PM")
    ap.add_argument("--private", action="store_true", help="don't schedule; leave it private")
    ap.add_argument("--long", help="the long video for Shorts: its slug (uploaded by this tool) or URL")
    ap.add_argument("--playlist", help="playlist id (default: config.json)")
    if fill:
        ap.add_argument("--video-id", help="the video to fill in (default: the upload titled like the slug)")
    ap.add_argument("--to", default="yt", help="platforms, comma-separated: yt,fb,ig (default yt)")
    ap.add_argument("--fb", choices=["scheduled", "public", "private"], help="Facebook visibility (default: same schedule as YouTube)")
    ap.add_argument("--ig", choices=["now", "scheduled", "hold"], default="now", help="Instagram (default now)")
    ap.add_argument("--dry-run", action="store_true", help="show what would be sent, call nothing")
    ap.add_argument("--force", action="store_true", help="upload even if youtube.json says it's done")
    args = ap.parse_args(argv)

    v = yt.local_video(args.slug)
    if not v:
        sys.exit(f"output/{args.slug}/ needs {args.slug}.mp4 and {args.slug}.upload.txt")
    if not v["titles"]:
        sys.exit("the kit has no TITLE section")
    if not 1 <= args.title <= len(v["titles"]):
        sys.exit(f"--title {args.title}: the kit has {len(v['titles'])} title options")
    url = long_url(args.long)
    description, comment = v["description"], v["comment"]
    if url:
        description = yt.PLACEHOLDER.sub(url, description)
        comment = yt.PLACEHOLDER.sub(url, comment)
    if yt.PLACEHOLDER.search(description + comment):
        sys.exit("the kit still has a <paste ... link> placeholder; pass --long <slug or URL>")

    args.to = {t.strip() for t in args.to.split(",")}
    cfg = yt.load_config()
    publish_at = None if args.private else (args.publish_at or yt.next_slot(cfg))
    if "yt" not in args.to:
        social(v, v["titles"][args.title - 1], description, args, publish_at)
        return

    rec = v["record"]
    if not fill and rec and not args.dry_run and not args.force:
        sys.exit(f"already uploaded: {rec['url']} ({rec['uploadedAt']}). Use `make fill` to update it, or --force.")
    video_id = None
    if fill and not args.dry_run:
        try:
            yt.credentials(interactive=True)
        except yt.YTError as e:
            sys.exit(str(e))
        video_id = args.video_id or (rec or {}).get("videoId") or find_draft(args.slug)

    try:
        f = yt.check_fields({
            "mode": "update" if fill else "insert", "videoId": video_id or ("x" * 11 if fill else None),
            "title": v["titles"][args.title - 1], "description": description, "tags": v["tags"],
            "comment": comment, "privacy": "scheduled" if publish_at else "private",
            "publishAt": publish_at, "thumbnail": pick_thumb(v, args.thumb),
            "playlist": args.playlist if args.playlist is not None else cfg["playlist"],
            "synthetic": cfg["containsSyntheticMedia"],
        }, args.slug)
    except yt.YTError as e:
        sys.exit(str(e))
    if fill and video_id:
        f["videoId"] = video_id

    print(f"video      output/{args.slug}/{v['video']}  ({'Short/vertical' if v['portrait'] else '16:9'})")
    if fill:
        print(f"fill in    {video_id or '(found at run time)'}")
    print(f"title      {f['title']}")
    print(f"thumbnail  {f['thumbnail'] or '(none: YouTube picks a frame)'}")
    print("privacy    private" + (f", scheduled for {f['publishAt']}" if f["publishAt"] else ""))
    print(f"playlist   {f['playlist'] or '(none)'}")
    print(f"synthetic  {f['synthetic']}")
    print(f"tags       {len(f['tags'])}: {', '.join(f['tags'])}")
    print("description ------------------------------------------")
    print(f["description"])
    print("------------------------------------------------------")
    if args.dry_run:
        social(v, f["title"], f["description"], args, publish_at)
        checklist(v, f, None)
        print("\ndry run: nothing sent")
        return

    try:
        if not fill:
            yt.credentials(interactive=True)

        def progress(stage, p=None):
            if stage == "upload" and p is not None:
                print(f"\r  uploading: {int(p * 100)}%", end="" if p < 1 else "\n", flush=True)
            elif stage != "upload":
                print(f"  {stage}…")

        record = yt.publish(args.slug, f, progress, force=args.force)
    except yt.YTError as e:
        sys.exit(str(e))
    print(f"\n{'filled in' if fill else 'uploaded'}: {record['url']}  ({record['privacy']}"
          + (f", publishes {record['publishAt']}" if record["publishAt"] else "") + ")")
    print(f"saved output/{args.slug}/youtube.json")
    social(v, f["title"], f["description"], args, publish_at)
    checklist(v, f, record)


if __name__ == "__main__":
    main()
