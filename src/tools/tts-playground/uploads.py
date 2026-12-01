"""Uploads tab: publish finished videos from videos/ to YouTube, Instagram (and Facebook), and
compare how each one does on each platform.

YouTube work lives in src/tools/youtube-upload/yt.py and Facebook/Instagram in meta.py (both
shared with the CLI). This module maps them onto /api/yt/*, /api/social/* and /api/analytics.
Sign-in and uploads run on background threads and report through "yt" server events:
{kind: "auth" | "publish", platform?: "facebook" | "instagram", ...}. A daemon thread posts
scheduled Instagram Reels at their slot (the Instagram API can't schedule).
"""

from __future__ import annotations

import re
import sys
import threading
import time
from pathlib import Path

import hub

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "youtube-upload"))
import meta  # noqa: E402
import yt  # noqa: E402

MEDIA_TYPES = {".mp4", ".png", ".jpg", ".jpeg"}
_jobs: dict[str, dict] = {}  # slug (YouTube) or slug:platform -> latest publish state
_lock = threading.Lock()
_auth = {"running": False}


def _emit(data: dict) -> None:
    hub.publish("yt", data)


def media_path(rel: str) -> Path | None:
    """/yt-media/<slug>/<file>: the video and thumbnails from videos/<slug>/ only."""
    parts = rel.split("/")
    if len(parts) != 2 or not yt.SLUG.fullmatch(parts[0]) or Path(parts[1]).name != parts[1]:
        return None
    p = yt.VIDEOS / parts[0] / parts[1]
    return p if p.suffix.lower() in MEDIA_TYPES and p.is_file() else None


def _connect(add: bool = False) -> None:
    try:
        yt.credentials(interactive=True, add=add)
        _emit({"kind": "auth", "ok": True, "status": yt.status()})
    except Exception as e:
        _emit({"kind": "auth", "ok": False, "error": str(e)})
    finally:
        _auth["running"] = False


def _meter(slug: str):
    """progress(stage, p) -> extra fields for an upload: bytes sent, total, speed (bytes/s over
    the last ~3 s) and seconds left."""
    video = yt.VIDEOS / slug / f"{slug}.mp4"
    total = video.stat().st_size if video.exists() else 0
    samples: list[tuple[float, float]] = []

    def measure(stage, p, now=None) -> dict:
        if stage != "upload" or p is None or not total:
            return {}
        now, sent = time.monotonic() if now is None else now, p * total
        if samples and sent < samples[-1][1]:
            samples.clear()  # resumed from an earlier offset
        samples.append((now, sent))
        while len(samples) > 2 and now - samples[0][0] > 3:
            samples.pop(0)
        (t0, b0) = samples[0]
        speed = (sent - b0) / (now - t0) if now > t0 and sent > b0 else None
        return {"sent": round(sent), "total": total, "speed": speed and round(speed),
                "eta": speed and round((total - sent) / speed)}

    return measure


def _publish(slug: str, fields: dict, force: bool) -> None:
    meter = _meter(slug)

    def progress(stage, p=None):
        with _lock:
            _jobs[slug] = {"slug": slug, "state": "running", "stage": stage, "progress": p, **meter(stage, p)}
        _emit({"kind": "publish", **_jobs[slug]})

    try:
        record = yt.publish(slug, fields, progress, force=force)
        state = {"slug": slug, "state": "done", "record": record}
    except yt.YTError as e:
        state = {"slug": slug, "state": "error", "error": str(e)}
    except Exception as e:
        state = {"slug": slug, "state": "error", "error": yt.api_error(e) if hasattr(e, "content") else str(e)}
    with _lock:
        _jobs[slug] = state
    _emit({"kind": "publish", **state})


PUBLISHERS = {"facebook": meta.publish_fb, "instagram": meta.publish_ig}


def _social(slug: str, platform: str, run) -> None:
    """Run one Facebook/Instagram job; `run(progress)` returns the record."""
    key, meter = f"{slug}:{platform}", _meter(slug)

    def progress(stage, p=None):
        with _lock:
            _jobs[key] = {"slug": slug, "platform": platform, "state": "running", "stage": stage, "progress": p,
                          **meter(stage, p)}
        _emit({"kind": "publish", **_jobs[key]})

    # Instagram borrows the Facebook Reel's thumbnail as its cover (meta.fb_cover), so let FB finish first.
    # ponytail: 20 min cap; if FB is still going, IG falls back to the first frame as before
    if platform == "instagram":
        for _ in range(600):
            if _jobs.get(f"{slug}:facebook", {}).get("state") != "running":
                break
            progress("waiting for Facebook cover")
            time.sleep(2)
    try:
        state = {"slug": slug, "platform": platform, "state": "done", "record": run(progress)}
    except Exception as e:
        state = {"slug": slug, "platform": platform, "state": "error", "error": str(e)}
    with _lock:
        _jobs[key] = state
    _emit({"kind": "publish", **state})


def _start(slug: str, platform: str, run) -> None:
    with _lock:
        _jobs[f"{slug}:{platform}"] = {"slug": slug, "platform": platform, "state": "running", "stage": "start", "progress": None}
    threading.Thread(target=_social, args=(slug, platform, run), daemon=True).start()


def _scheduler() -> None:
    # ponytail: in-process timer, needs the playground running and the Mac awake; launchd job if that bites
    def done(slug, rec, err):
        state = {"slug": slug, "platform": "instagram", "state": "error" if err else "done", "record": rec, "error": err}
        with _lock:
            _jobs[f"{slug}:instagram"] = state
        _emit({"kind": "publish", **state})

    while True:
        try:
            meta.run_due(done)
        except Exception:
            pass  # no .env keys yet, network down, ...: try again next minute
        time.sleep(60)


threading.Thread(target=_scheduler, daemon=True).start()


def social_of(slug: str) -> dict:
    return {p: meta.record_of(slug, p) for p in PUBLISHERS}


def analytics(fresh: bool = False) -> dict:
    """One row per video with each platform's lifetime numbers (FB/IG only report lifetime),
    plus follower counts. The page filters rows by publish date itself."""
    notes, rows, followers = [], {}, {}
    if yt.credentials():
        try:
            ins = yt.insights(28, fresh=fresh)
            followers["youtube"] = ins["channel"]["subscribers"]
            for v in ins["videos"]:
                rows[v["slug"] or v["id"]] = {
                    "key": v["slug"] or v["id"], "slug": v["slug"], "title": v["title"], "thumb": v["thumb"],
                    "publishedAt": v["publishedAt"], "short": v["short"], "duration": v["duration"],
                    "youtube": {"id": v["id"], "url": f"https://youtu.be/{v['id']}", "views": v["views"],
                                "avgWatch": v["avgDuration"] if v["analyticsViews"] else None,
                                "avgPercent": v["avgPercent"] if v["analyticsViews"] else None,
                                "likes": v["likes"], "comments": v["comments"], "shares": v["shares"],
                                "saves": None, "follows": v["subs"], "impressions": v["impressions"], "ctr": v["ctr"]},
                }
        except Exception as e:
            notes.append(f"YouTube: {yt.api_error(e) if hasattr(e, 'content') else e}")
    else:
        notes.append("YouTube isn't connected.")
    try:
        acc = meta.account(fresh)
        followers |= {p: acc[p]["followers"] for p in PUBLISHERS}
    except Exception as e:
        notes.append(str(e))
    for v in yt.local_videos():
        for platform, rec in social_of(v["slug"]).items():
            if not rec or (platform == "instagram" and not rec.get("mediaId")):
                continue
            row = rows.setdefault(v["slug"], {
                "key": v["slug"], "slug": v["slug"], "title": v["titles"][0] if v["titles"] else v["slug"],
                "thumb": f"/yt-media/{v['slug']}/{v['thumbnails'][0]}" if v["thumbnails"] else None,
                "publishedAt": rec.get("liveAt") or rec.get("publishAt") or rec["uploadedAt"],
                "short": v["portrait"], "duration": v["duration"]})
            try:
                stats = meta.media_insights(platform, rec, fresh)
            except Exception as e:  # e.g. a scheduled post that isn't live yet
                stats = {"error": str(e)}
            row[platform] = {"url": rec["url"], "state": rec["state"], **stats}
    return {"videos": list(rows.values()), "followers": followers, "notes": notes, "fetchedAt": time.time()}


def _fresh(qs: dict) -> bool:
    return (qs.get("fresh") or ["0"])[0] == "1"


def handle_get(path: str, qs: dict):
    """Returns (status, body) for /api/yt/* GETs, or None if the path isn't ours."""
    if not path.startswith(("/api/yt/", "/api/social/", "/api/analytics")):
        return None
    try:
        if path == "/api/social/status":
            try:
                return 200, {"connected": True, "account": meta.account(_fresh(qs))}
            except yt.YTError as e:
                return 200, {"connected": False, "error": str(e)}
        if path == "/api/analytics":
            return 200, analytics(_fresh(qs))
        if path == "/api/yt/status":
            return 200, yt.status() | {"connecting": _auth["running"]}
        if path == "/api/yt/local":
            with _lock:
                jobs = dict(_jobs)
            videos = yt.local_videos()
            matches, match_error = {}, None
            if yt.credentials():
                try:
                    matches = yt.match_channel(fresh=_fresh(qs))
                except Exception as e:  # the list still works offline
                    match_error = yt.api_error(e) if hasattr(e, "content") else str(e)
            for v in videos:
                v["match"] = matches.get(v["slug"])
                v["social"] = social_of(v["slug"])
                v["reel"] = meta.is_reel(v)
            return 200, {"videos": videos, "jobs": jobs, "config": yt.load_config(), "matchError": match_error}
        if path == "/api/yt/channel-videos":
            return 200, {"videos": yt.channel_videos(fresh=_fresh(qs))}
        if path == "/api/yt/playlists":
            return 200, {"playlists": yt.playlists(fresh=_fresh(qs))}
        if path == "/api/yt/insights":
            days = int((qs.get("days") or ["28"])[0])
            if days not in {7, 28, 90, 365}:
                return 400, {"error": "Pick 7, 28, 90 or 365 days."}
            return 200, yt.insights(days, fresh=_fresh(qs))
        m = re.fullmatch(r"/api/yt/video/([\w-]{11})", path)
        if m:
            return 200, yt.video_insights(m.group(1), fresh=_fresh(qs))
    except yt.YTError as e:
        return 409, {"error": str(e)}
    except Exception as e:
        return 502, {"error": yt.api_error(e) if hasattr(e, "content") else str(e)}
    return 404, {"error": "Not found."}


def handle_post(path: str, body: dict):
    if not path.startswith(("/api/yt/", "/api/social/")):
        return None
    try:
        if path in {"/api/social/publish", "/api/social/golive"}:
            slug, platform = str(body.get("slug") or ""), body.get("platform")
            if not yt.SLUG.fullmatch(slug) or not yt.local_video(slug):
                return 404, {"error": "That video isn't in videos/."}
            if platform not in PUBLISHERS or (path.endswith("golive") and platform != "instagram"):
                return 400, {"error": "Unknown platform."}
            with _lock:
                if _jobs.get(f"{slug}:{platform}", {}).get("state") == "running":
                    return 409, {"error": f"Already posting this one to {platform.title()}."}
            if path.endswith("golive"):
                _start(slug, platform, lambda progress: meta.go_live(slug, progress))
            else:
                if platform == "instagram" and not (body.get("fields") or {}).get("account"):
                    return 400, {"error": "Pick the Instagram account to post to."}
                fields = meta.check_fields(platform, body.get("fields") or {})
                force = bool(body.get("force"))
                _start(slug, platform, lambda progress: PUBLISHERS[platform](slug, fields, progress, force=force))
            return 202, {"started": True}
        if path == "/api/yt/connect":
            add = bool(body.get("add"))
            if not add and yt.credentials():
                return 200, yt.status()
            if not yt.client_secret():
                return 409, {"error": "No GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET in .env (see the README)."}
            if not _auth["running"]:
                _auth["running"] = True
                threading.Thread(target=_connect, args=(add,), daemon=True).start()
            return 202, {"connecting": True}
        if path == "/api/yt/switch":
            with _lock:
                if any(":" not in k and j.get("state") == "running" for k, j in _jobs.items()):
                    return 409, {"error": "Wait for the YouTube upload to finish before switching channels."}
            yt.switch(str(body.get("id") or ""))
            return 200, yt.status()
        if path == "/api/yt/disconnect":
            yt.disconnect()
            return 200, yt.status()
        if path == "/api/yt/publish":
            slug = str(body.get("slug") or "")
            if not yt.SLUG.fullmatch(slug) or not yt.local_video(slug):
                return 404, {"error": "That video isn't in videos/."}
            if not yt.credentials():
                return 409, {"error": "Connect YouTube first."}
            channel = str(body.get("channel") or "")
            if channel not in yt.accounts():
                return 400, {"error": "Pick the YouTube channel to upload to."}
            with _lock:
                if _jobs.get(slug, {}).get("state") == "running":
                    return 409, {"error": "Already publishing this one."}
                if any(":" not in k and j.get("state") == "running" for k, j in _jobs.items()):
                    return 409, {"error": "Wait for the other YouTube upload to finish (it's on another channel)."}
            if yt.read_env().get("GOOGLE_REFRESH_TOKEN") != yt.accounts()[channel]["refresh"]:
                yt.switch(channel)
            fields = yt.check_fields(body.get("fields") or {}, slug)
            if fields["mode"] == "update" and not (body.get("fields") or {}).get("confirmPublic"):
                items = yt.service().videos().list(part="status", id=fields["videoId"]).execute().get("items") or []
                if items and items[0]["status"]["privacyStatus"] == "public":
                    return 409, {"error": "That video is public: confirm the replace in the dialog first."}
            with _lock:
                _jobs[slug] = {"slug": slug, "state": "running", "stage": "start", "progress": None}
            threading.Thread(target=_publish, args=(slug, fields, bool(body.get("force"))), daemon=True).start()
            return 202, {"started": True}
        if path == "/api/yt/comment":
            slug = str(body.get("slug") or "")
            if not yt.SLUG.fullmatch(slug):
                return 400, {"error": "Bad slug."}
            return 200, {"record": yt.post_comment(slug)}
    except yt.YTError as e:
        return 409, {"error": str(e)}
    except Exception as e:
        return 502, {"error": yt.api_error(e) if hasattr(e, "content") else str(e)}
    return 404, {"error": "Not found."}
