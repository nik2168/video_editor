"""Facebook Page + Instagram publishing and insights (Meta Graph API, Facebook-login flavour).

- Auth: never-expiring Page tokens in the repo-root .env. Tropical Nik: META_PAGE_TOKEN,
  META_PAGE_ID, META_IG_USER_ID. Otis: META_OTIS_PAGE_TOKEN, META_OTIS_IG_USER_ID, filled in by
  `upload.py meta-accounts` from the user token (FACEBOOK_INSTA_EXTEND_TOKEN).
- Facebook: a portrait video up to 90 s goes up as a Reel (/video_reels), anything else as a
  Page video (/videos, chunked). Public now, scheduled, or private (an unpublished draft).
- Instagram: always a Reel. The API can't schedule or make private, so "held" uploads the
  container and waits for go_live(), and "scheduled" is posted at the slot by the playground's
  scheduler (run_due).
- Records: videos/<slug>/config/{facebook,instagram}.json, next to youtube.json.

Standard library only.
"""

from __future__ import annotations

import json
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yt

VERSION = "v25.0"
GRAPH = f"https://graph.facebook.com/{VERSION}"
GRAPH_VIDEO = f"https://graph-video.facebook.com/{VERSION}"
RUPLOAD = "https://rupload.facebook.com"
CAPTION_MAX = 2200
HASHTAGS = 5
REEL_MAX_FB = 90  # seconds; longer or landscape goes up as a normal Page video
LATE_MAX = timedelta(hours=2)  # a scheduled IG post the playground missed by more waits for "Post now"


# Instagram account -> (.env key of its IG user id, .env key of its Page token)
IG_ACCOUNTS = {"tropical": ("META_IG_USER_ID", "META_PAGE_TOKEN"),
               "otis": ("META_OTIS_IG_USER_ID", "META_OTIS_PAGE_TOKEN")}


def ig_creds(account: str) -> tuple[str, str]:
    if account not in IG_ACCOUNTS:
        raise yt.YTError(f"Unknown Instagram account {account!r}: use {', '.join(IG_ACCOUNTS)}.")
    e, (id_key, tok_key) = yt.read_env(), IG_ACCOUNTS[account]
    if not (e.get(id_key) and e.get(tok_key)):
        raise yt.YTError(f"Missing {id_key} / {tok_key} in .env: run `upload.py meta-accounts`.")
    return e[id_key], e[tok_key]


def link_accounts() -> list[dict]:
    """List the Pages the user token manages with their linked Instagram account, and save each
    pair's never-expiring Page token to .env (Tropical: META_*, Otis: META_OTIS_*)."""
    e = yt.read_env()
    user = e.get("FACEBOOK_INSTA_EXTEND_TOKEN") or e.get("FACEBOOK_INSTA_ACCESS_TOKEN")
    if not user:
        raise yt.YTError("No FACEBOOK_INSTA_EXTEND_TOKEN in .env.")
    q = urllib.parse.urlencode({"fields": "name,access_token,instagram_business_account{id,username}",
                                "access_token": user})
    pages = _call(urllib.request.Request(f"{GRAPH}/me/accounts?{q}")).get("data", [])
    out = []
    for pg in pages:
        ig = pg.get("instagram_business_account") or {}
        out.append({"page": pg["name"], "pageId": pg["id"], "ig": ig.get("username"), "igId": ig.get("id")})
        name = (ig.get("username", "") + pg["name"]).lower()
        if ig and "otis" in name:
            yt.set_env("META_OTIS_IG_USER_ID", ig["id"])
            yt.set_env("META_OTIS_PAGE_TOKEN", pg["access_token"])
        elif ig and "tropical" in name:
            yt.set_env("META_PAGE_ID", pg["id"])
            yt.set_env("META_IG_USER_ID", ig["id"])
            yt.set_env("META_PAGE_TOKEN", pg["access_token"])
    return out


def env() -> dict:
    e = yt.read_env()
    missing = [k for k in ("META_PAGE_TOKEN", "META_PAGE_ID", "META_IG_USER_ID") if not e.get(k)]
    if missing:
        raise yt.YTError(f"Missing {', '.join(missing)} in .env.")
    return e


def _call(req: urllib.request.Request, timeout: int = 120) -> dict:
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            body = json.loads(raw)
            err = body.get("error") or body.get("debug_info") or {}
            msg = err.get("error_user_msg") or err.get("message") or raw.decode(errors="replace")[:300]
        except Exception:
            msg = raw.decode(errors="replace")[:300] or str(e)
        raise yt.YTError(f"Meta: {msg}") from None


def graph(method: str, path: str, base: str = GRAPH, token: str | None = None, **params) -> dict:
    params["access_token"] = token or env()["META_PAGE_TOKEN"]
    data = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    if method == "GET":
        return _call(urllib.request.Request(f"{base}/{path}?{data}"))
    return _call(urllib.request.Request(f"{base}/{path}", data=data.encode(), method=method))


def _rupload(url: str, video: Path, progress=lambda p: None, token: str | None = None) -> dict:
    """Meta's binary upload (Reels and IG resumable containers). A dropped connection is common
    on big files here: ask the server how much arrived (GET → {"offset": n}) and send the rest."""
    data, auth = video.read_bytes(), {"Authorization": f"OAuth {token or env()['META_PAGE_TOKEN']}"}
    offset, stuck, why = 0, 0, ""
    for attempt in range(8):
        progress(offset / len(data))
        def body(start=offset, step=1 << 20):  # 1 MB slices so the bar moves while the POST runs
            for i in range(start, len(data), step):
                yield data[i:i + step]
                progress(min(i + step, len(data)) / len(data))
        req = urllib.request.Request(url, data=body(), method="POST", headers={
            **auth, "offset": str(offset), "file_size": str(len(data)), "Content-Type": "application/octet-stream",
            "Content-Length": str(len(data) - offset)})
        try:
            res = _call(req, timeout=900)
            if "debug_info" not in res:  # {"success": true} / {"h": ...}
                return res
            why = str(res["debug_info"])[:200]
        except (urllib.error.URLError, ConnectionError, TimeoutError, yt.YTError) as e:
            why = str(e)  # incl. Meta's "Request processing failed" at the end of a long upload: resume from offset
        time.sleep(3 * (attempt + 1))
        got = int(_call(urllib.request.Request(url, headers=auth), 60).get("offset", 0))
        stuck = stuck + 1 if got <= offset else 0
        offset = got
        if offset >= len(data):
            return {"success": True}
        if stuck >= 2:  # Meta kept nothing new twice: stop resending the whole file and say why
            raise yt.YTError(f"Meta won't accept this upload: {why}")
    raise yt.YTError(f"The upload kept dropping: {why}")


def small_copy(video: Path) -> Path:
    """An 8 Mbps copy for Meta uploads (<slug>.meta.mp4, cached). Our renders are ~22 Mbps and Meta
    re-encodes to ~5-8 anyway, so this only cuts upload time (~3x). YouTube keeps the master.
    A video already under that rate goes as it is: re-encoding it at 8 Mbps would make it bigger."""
    rate = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=bit_rate", "-of", "csv=p=0", str(video)],
                          capture_output=True, text=True).stdout.strip()
    if rate.isdigit() and int(rate) <= 10_000_000:
        return video
    out = video.with_suffix(".meta.mp4")
    if out.exists() and out.stat().st_mtime >= video.stat().st_mtime:
        return out
    tmp = out.with_suffix(".tmp.mp4")
    # ponytail: fixed 8 Mbps, plenty for 1080x1920 Reels
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-c:v", "libx264", "-preset", "fast",
                    "-b:v", "8M", "-maxrate", "10M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(out)
    return out


def _multipart(path: str, fields: dict, file_field: str, blob: bytes, base: str = GRAPH_VIDEO) -> dict:
    boundary = uuid.uuid4().hex
    fields = {**fields, "access_token": env()["META_PAGE_TOKEN"]}
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
             for k, v in fields.items() if v is not None]
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="blob"\r\n'
                 f"Content-Type: application/octet-stream\r\n\r\n".encode() + blob + b"\r\n")
    body = b"".join(parts) + f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{base}/{path}", data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    return _call(req, timeout=900)


# ---------- records ----------

def record_of(slug: str, platform: str) -> dict | None:
    p = yt.record_path(slug, platform)
    return json.loads(p.read_text()) if p.exists() else None


def write_record(slug: str, platform: str, record: dict) -> None:
    p = yt.record_path(slug, platform)
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(record, indent=2) + "\n")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------- fields ----------

def is_reel(v: dict) -> bool:
    """Facebook Reels must be vertical and at most 90 s."""
    return bool(v["portrait"]) and (v["duration"] or 0) <= REEL_MAX_FB


def yt_thumbnail(slug: str) -> str | None:
    """The thumbnail YouTube shows now, saved as output/<slug>/thumbnail-youtube.jpg. Shorts keep
    the 9:16 file the upload record names (YouTube's own image of a Short is landscape)."""
    v, rec = yt.local_video(slug), yt.record_of(slug) or {}
    if v["portrait"]:
        return rec.get("thumbnail") or (v["thumbnails"][0] if v["thumbnails"] else None)
    vid = rec.get("videoId") or (yt.match_channel().get(slug) or {}).get("id")
    if not vid:
        return None
    for size in ("maxresdefault", "sddefault", "hqdefault"):
        try:
            with urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{size}.jpg", timeout=30) as r:
                (yt.VIDEOS / slug / "thumbnail-youtube.jpg").write_bytes(r.read())
            return "thumbnail-youtube.jpg"
        except urllib.error.HTTPError:
            continue
    return None


def caption(title: str, description: str, tags: list[str]) -> str:
    """Title, the description's first paragraph, then a few hashtags from the tags."""
    first = next((p.strip() for p in description.split("\n\n") if p.strip()), "")
    tags_ = " ".join("#" + "".join(ch for ch in t.title() if ch.isalnum()) for t in tags[:HASHTAGS])
    body = "\n\n".join(x for x in (title, first, tags_) if x)
    return body[:CAPTION_MAX]


def check_fields(platform: str, f: dict) -> dict:
    """{caption, privacy, publishAt, title, thumbnail} → validated. Privacy per platform:
    facebook: scheduled | public | private, instagram: now | scheduled | hold."""
    allowed = {"facebook": {"scheduled", "public", "private"}, "instagram": {"now", "scheduled", "hold"}}[platform]
    problems = []
    cap = str(f.get("caption") or "").strip()
    if not cap:
        problems.append("The caption is empty.")
    if len(cap) > CAPTION_MAX:
        problems.append(f"The caption is {len(cap)} characters (max {CAPTION_MAX}).")
    privacy = f.get("privacy")
    if privacy not in allowed:
        problems.append(f"{platform.title()} visibility must be one of {', '.join(sorted(allowed))}.")
    publish_at = None
    if privacy == "scheduled":
        try:
            dt = datetime.fromisoformat(str(f.get("publishAt") or "").replace("Z", "+00:00"))
            dt = dt.astimezone() if dt.tzinfo is None else dt
            if dt <= datetime.now(timezone.utc) + timedelta(minutes=10 if platform == "facebook" else 1):
                problems.append("The schedule time has to be at least 10 minutes away.")
            publish_at = dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            problems.append("Pick a date and time to schedule it.")
    if problems:
        raise yt.YTError(" ".join(problems))
    account = f.get("account") or "tropical"
    if platform == "instagram" and account not in IG_ACCOUNTS:
        problems.append(f"Instagram account must be one of {', '.join(IG_ACCOUNTS)}.")
    if problems:
        raise yt.YTError(" ".join(problems))
    return {"caption": cap, "privacy": privacy, "publishAt": publish_at, "account": account,
            "title": str(f.get("title") or "").strip()[:255], "thumbnail": f.get("thumbnail") or None}


def _ts(iso: str) -> int:
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())


# ---------- publish ----------

def publish_fb(slug: str, fields: dict, progress=lambda stage, p=None: None, force: bool = False) -> dict:
    v = yt.local_video(slug)
    prev = record_of(slug, "facebook")
    if prev and not force:
        raise yt.YTError(f"Already on Facebook: {prev['url']}")
    e, video = env(), yt.VIDEOS / slug / f"{slug}.mp4"
    page, reel = e["META_PAGE_ID"], is_reel(v)
    state = {"public": "live", "scheduled": "scheduled", "private": "draft"}[fields["privacy"]]
    progress("upload", 0.0)
    if reel:
        start = graph("POST", f"{page}/video_reels", upload_phase="start")
        vid = start["video_id"]
        progress("compress")
        _rupload(start["upload_url"], small_copy(video), lambda p: progress("upload", p))
        progress("upload", 1.0)
        progress("finish")
        graph("POST", f"{page}/video_reels", upload_phase="finish", video_id=vid, description=fields["caption"],
              video_state={"live": "PUBLISHED", "scheduled": "SCHEDULED", "draft": "DRAFT"}[state],
              scheduled_publish_time=_ts(fields["publishAt"]) if fields["publishAt"] else None)
    else:
        size = video.stat().st_size
        s = graph("POST", f"{page}/videos", base=GRAPH_VIDEO, upload_phase="start", file_size=size)
        vid, sess, lo, hi = s["video_id"], s["upload_session_id"], int(s["start_offset"]), int(s["end_offset"])
        with video.open("rb") as fh:
            while lo < hi:
                fh.seek(lo)
                chunk = fh.read(hi - lo)
                for attempt in range(5):  # a dropped connection mid-chunk: resend the same chunk
                    try:
                        r = _multipart(f"{page}/videos", {"upload_phase": "transfer", "upload_session_id": sess,
                                                           "start_offset": lo}, "video_file_chunk", chunk)
                        break
                    except (urllib.error.URLError, ConnectionError, TimeoutError):
                        if attempt == 4:
                            raise
                        time.sleep(5 * (attempt + 1))
                lo, hi = int(r["start_offset"]), int(r["end_offset"])
                progress("upload", lo / size)
        progress("finish")
        graph("POST", f"{page}/videos", base=GRAPH_VIDEO, upload_phase="finish", upload_session_id=sess,
              title=fields["title"] or None, description=fields["caption"],
              published="true" if state == "live" else "false",
              scheduled_publish_time=_ts(fields["publishAt"]) if fields["publishAt"] else None)
    record = {"id": vid, "kind": "reel" if reel else "video",
              "url": f"https://www.facebook.com/reel/{vid}" if reel else f"https://www.facebook.com/{page}/videos/{vid}",
              "state": state, "publishAt": fields["publishAt"], "uploadedAt": _now(), "warnings": []}
    write_record(slug, "facebook", record)
    if fields["thumbnail"]:
        # Like YouTube, a cover set mid-processing gets replaced by an auto frame: wait for processing.
        # ponytail: 15 min cap, then set it anyway
        progress("processing")
        for _ in range(90):
            if graph("GET", vid, fields="status").get("status", {}).get("processing_phase", {}).get("status") in {"complete", "error"}:
                break
            time.sleep(10)
        progress("thumbnail")
        try:
            _multipart(f"{vid}/thumbnails", {"is_preferred": "true"}, "source",
                       yt.thumb_file(yt.VIDEOS / slug / fields["thumbnail"]).read_bytes(), base=GRAPH)
        except yt.YTError as err:
            record["warnings"].append(f"Thumbnail not set: {err}")
            write_record(slug, "facebook", record)
    yt._cache.clear()
    return record


def fb_cover(slug: str) -> str | None:
    """The Facebook Reel's chosen thumbnail as a public URL: Instagram only takes a cover by URL."""
    fb = record_of(slug, "facebook")
    if not fb or fb.get("kind") != "reel":
        return None
    thumbs = graph("GET", fb["id"], fields="thumbnails{uri,is_preferred}").get("thumbnails", {}).get("data", [])
    return next((t["uri"] for t in thumbs if t.get("is_preferred")), None)


def _ig_upload(slug: str, cap: str, progress, account: str = "tropical") -> str:
    """Upload a Reel container and wait until Instagram has processed it. Returns its id.
    Cover: the Facebook Reel's thumbnail when there is one, else the first frame."""
    ig, tok = ig_creds(account)
    cover = fb_cover(slug) if account == "tropical" else None  # the FB Reel record is the Tropical page's
    c = graph("POST", f"{ig}/media", token=tok, media_type="REELS", upload_type="resumable", caption=cap,
              share_to_feed="true", cover_url=cover, thumb_offset=None if cover else 0)
    progress("compress")
    _rupload(c["uri"], small_copy(yt.VIDEOS / slug / f"{slug}.mp4"), lambda p: progress("upload", p), tok)
    progress("processing")
    for _ in range(120):  # up to 10 minutes
        st = graph("GET", c["id"], token=tok, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return c["id"]
        if st.get("status_code") in {"ERROR", "EXPIRED"}:
            raise yt.YTError(f"Instagram couldn't process the video: {st.get('status') or st['status_code']}")
        time.sleep(5)
    raise yt.YTError("Instagram is still processing after 10 minutes. Try Post now later.")


def _ig_publish(slug: str, record: dict, progress) -> dict:
    progress("publish")
    ig, tok = ig_creds(record.get("account", "tropical"))
    media = graph("POST", f"{ig}/media_publish", token=tok, creation_id=record["containerId"])
    link = graph("GET", media["id"], token=tok, fields="permalink").get("permalink")
    record.update(mediaId=media["id"], url=link or record.get("url"), state="live", liveAt=_now())
    write_record(slug, "instagram", record)
    yt._cache.clear()
    return record


def publish_ig(slug: str, fields: dict, progress=lambda stage, p=None: None, force: bool = False) -> dict:
    prev = record_of(slug, "instagram")
    if prev and prev.get("state") == "live" and not force:
        raise yt.YTError(f"Already on Instagram: {prev['url']}")
    account = fields.get("account") or "tropical"
    ig_creds(account)  # fail before anything is saved
    record = {"account": account, "containerId": None, "mediaId": None, "url": None, "caption": fields["caption"],
              "state": fields["privacy"] if fields["privacy"] != "now" else "uploading",
              "publishAt": fields["publishAt"], "uploadedAt": _now()}
    if fields["privacy"] == "scheduled":  # containers expire in 24 h, so the upload happens at the slot
        write_record(slug, "instagram", record)
        return record
    record["containerId"] = _ig_upload(slug, fields["caption"], progress, account)
    record["state"] = "held" if fields["privacy"] == "hold" else "uploading"
    write_record(slug, "instagram", record)
    return record if fields["privacy"] == "hold" else _ig_publish(slug, record, progress)


def go_live(slug: str, progress=lambda stage, p=None: None) -> dict:
    """Publish a held, scheduled or missed Instagram Reel now."""
    rec = record_of(slug, "instagram")
    if not rec or rec.get("state") == "live":
        raise yt.YTError("Nothing waiting on Instagram for this video.")
    account = rec.get("account", "tropical")
    tok = ig_creds(account)[1]
    fresh = rec.get("containerId") and graph("GET", rec["containerId"], token=tok, fields="status_code").get("status_code") == "FINISHED"
    if not fresh:
        rec["containerId"] = _ig_upload(slug, rec["caption"], progress, account)
        write_record(slug, "instagram", rec)
    return _ig_publish(slug, rec, progress)


def due(now: datetime | None = None) -> list[tuple[str, bool]]:
    """(slug, on_time) for every scheduled Instagram post whose time has come."""
    now = now or datetime.now(timezone.utc)
    out = []
    for p in yt.VIDEOS.glob("*/config/instagram.json"):
        rec = json.loads(p.read_text())
        if rec.get("state") == "scheduled" and rec.get("publishAt"):
            at = datetime.fromisoformat(rec["publishAt"].replace("Z", "+00:00"))
            if at <= now:
                out.append((p.parent.parent.name, now - at <= LATE_MAX))
    return out


def run_due(on_done=lambda slug, rec, err: None) -> None:
    """One scheduler tick: post what's due on time, mark what was missed by far as "missed"."""
    for slug, on_time in due():
        rec = record_of(slug, "instagram")
        if not on_time:
            rec["state"] = "missed"
            write_record(slug, "instagram", rec)
            on_done(slug, rec, "Missed the Instagram slot (the playground was off). Use Post now.")
            continue
        try:
            on_done(slug, go_live(slug), None)
        except Exception as err:
            on_done(slug, rec, str(err))


# ---------- account + insights ----------

def account(fresh: bool = False) -> dict:
    def get():
        e = env()
        fb = graph("GET", e["META_PAGE_ID"], fields="name,followers_count,link,picture{url}")
        ig = graph("GET", e["META_IG_USER_ID"], fields="username,followers_count,media_count,profile_picture_url")
        return {"facebook": {"name": fb["name"], "followers": fb.get("followers_count", 0), "url": fb.get("link"),
                             "thumb": fb.get("picture", {}).get("data", {}).get("url")},
                "instagram": {"name": "@" + ig["username"], "followers": ig.get("followers_count", 0),
                              "url": f"https://instagram.com/{ig['username']}", "thumb": ig.get("profile_picture_url")}}
    return yt.cached("meta:account", get, fresh, yt.LIVE_TTL)


IG_METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "ig_reels_avg_watch_time", "follows"]


def _ig_insights(media_id: str) -> dict:
    def query(metrics):
        rows = graph("GET", f"{media_id}/insights", metric=",".join(metrics)).get("data", [])
        return {r["name"]: (r.get("values") or [{}])[0].get("value", r.get("total_value", {}).get("value")) for r in rows}
    try:
        return query(IG_METRICS)
    except yt.YTError:  # one unsupported metric fails the lot: ask one by one, keep what works
        out = {}
        for m in IG_METRICS:
            try:
                out |= query([m])
            except yt.YTError:
                pass
        return out


def _fb_insights(video_id: str) -> dict:
    rows = graph("GET", f"{video_id}/video_insights").get("data", [])
    return {r["name"]: (r.get("values") or [{}])[0].get("value") for r in rows}


def media_insights(platform: str, rec: dict, fresh: bool = False) -> dict:
    """One shape for both: views, avgWatch (s), likes, comments, shares, saves, follows (None = not reported)."""
    def get():
        if platform == "instagram":
            m = _ig_insights(rec["mediaId"])
            avg = m.get("ig_reels_avg_watch_time")
            return {"views": m.get("views"), "reach": m.get("reach"), "avgWatch": avg / 1000 if avg is not None else None,
                    "likes": m.get("likes"), "comments": m.get("comments"), "shares": m.get("shares"),
                    "saves": m.get("saved"), "follows": m.get("follows")}
        m = _fb_insights(rec["id"])
        social = m.get("post_video_social_actions") or m.get("post_video_social_actions_count_unique") or {}
        social = social if isinstance(social, dict) else {}
        reactions = m.get("post_video_likes_by_reaction_type")
        avg = m.get("post_video_avg_time_watched", m.get("total_video_avg_time_watched"))
        return {"views": m.get("blue_reels_play_count", m.get("fb_reels_total_plays", m.get("total_video_views"))),
                "reach": m.get("post_impressions_unique", m.get("total_video_impressions_unique")),
                "avgWatch": avg / 1000 if avg is not None else None,
                "likes": sum(reactions.values()) if isinstance(reactions, dict) else social.get("REACTION", social.get("LIKE")),
                "comments": social.get("COMMENT"), "shares": social.get("SHARE"), "saves": None,
                "follows": m.get("post_video_followers")}
    key = rec.get("mediaId") or rec.get("id")
    return yt.cached(f"meta:{platform}:{key}", get, fresh)
