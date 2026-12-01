"""YouTube helpers shared by the uploader CLI (upload.py) and the playground's Uploads tab.

- Upload kits: videos/<slug>/upload.txt parsed into title options, description,
  tags, pinned comment, thumbnails and notes.
- Auth: one OAuth sign-in (GOOGLE_* in the repo-root .env) covering upload, edit and analytics.
- Publish: a new upload (videos.insert) or filling in a video already on the channel
  (videos.update, e.g. one dragged into Studio), then thumbnail + playlist.
- Insights: channel totals, per-video stats, retention curves and traffic sources
  from the YouTube Analytics API.

Google libraries are imported lazily so callers can load this without them.
"""

from __future__ import annotations

import json
import random
import re
import subprocess
import tempfile
import threading
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
VIDEOS = ROOT / "videos"  # videos/<slug>/{<slug>.mp4, upload.txt, thumbnail.*, config/youtube.json}
VIDEOS_SRC = ROOT / "src" / "hyperframes" / "videos"
ENV = ROOT / ".env"
CONFIG = HERE / "config.json"
ACCOUNTS = ROOT / ".yt-accounts.json"  # every signed-in channel: {channelId: {title, thumb, refresh}}

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    # edit videos, thumbnails, playlists, comments
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
# "<paste the long video link>", "<PASTE LINK TO \"Claude Code Mods Explained\">", ...
PLACEHOLDER = re.compile(r"<\s*paste[^>]*>", re.I)
THUMB_MAX = 2 * 1024 * 1024
TAGS_MAX = 500
TITLE_MAX = 100
DESC_MAX = 5000
RETRY_STATUS = {500, 502, 503, 504}
VIDEO_ID = re.compile(r"[\w-]{11}")
SLUG = re.compile(r"[\w-]{1,80}")


class YTError(Exception):
    """A problem worth showing to the user as-is."""


# ---------- config + auth ----------

def load_config() -> dict:
    cfg = {"playlist": "", "categoryId": "28", "language": "en", "containsSyntheticMedia": False,
           "defaultPublishTime": "19:30"}
    if CONFIG.exists():
        cfg.update(json.loads(CONFIG.read_text()))
    return cfg


def next_slot(cfg: dict | None = None, now: datetime | None = None) -> str:
    """The default publish time in local time: today at defaultPublishTime (7:30 PM IST = 10 AM ET)
    if that is at least 30 min away (time for YouTube to finish HD), otherwise tomorrow."""
    hh, mm = map(int, (cfg or load_config())["defaultPublishTime"].split(":"))
    now = now or datetime.now()
    slot = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if slot - now < timedelta(minutes=30):
        slot += timedelta(days=1)
    return slot.strftime("%Y-%m-%dT%H:%M")


def read_env() -> dict:
    """KEY=VALUE lines of the repo-root .env (all secrets live there)."""
    if not ENV.exists():
        return {}
    pairs = (l.split("=", 1) for l in ENV.read_text().splitlines() if "=" in l and not l.lstrip().startswith("#"))
    return {k.strip(): v.strip().strip('"\'') for k, v in pairs}


def set_env(key: str, value: str | None) -> None:
    """Replace, append (or with None remove) one KEY=VALUE line in .env, leaving the rest untouched."""
    lines = ENV.read_text().splitlines() if ENV.exists() else []
    lines = [l for l in lines if not l.startswith(key + "=")] + ([f"{key}={value}"] if value else [])
    ENV.write_text("\n".join(lines) + "\n")
    ENV.chmod(0o600)


def client_secret() -> dict | None:
    """The OAuth client (GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET in .env) as Google's client config."""
    env = read_env()
    if not (env.get("GOOGLE_CLIENT_ID") and env.get("GOOGLE_CLIENT_SECRET")):
        return None
    return {"installed": {"client_id": env["GOOGLE_CLIENT_ID"], "client_secret": env["GOOGLE_CLIENT_SECRET"],
                          "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                          "token_uri": "https://oauth2.googleapis.com/token",
                          "redirect_uris": ["http://localhost"]}}


_creds = None
# googleapiclient services share one httplib2 connection and aren't thread-safe, and the
# playground serves requests on many threads: each thread builds its own.
_local = threading.local()
_auth_lock = threading.Lock()


def _thread_services() -> dict:
    gen = getattr(_local, "gen", None)
    if gen is not _creds:
        _local.gen, _local.services = _creds, {}
    return _local.services


def credentials(interactive: bool = False, add: bool = False):
    """Saved credentials covering every scope, refreshed if needed. With interactive=True,
    a missing or narrower token opens the browser for consent. add=True always opens the
    account chooser to sign in one more channel, which becomes the active one."""
    global _creds
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        raise YTError("Google libraries missing: start it with `make playground` / `uv run --group youtube`.")

    with _auth_lock:
        creds = None if add else _creds
        secret = client_secret()
        refresh = None if add else read_env().get("GOOGLE_REFRESH_TOKEN")
        if creds is None and secret and refresh:
            c = secret["installed"]
            creds = Credentials(None, refresh_token=refresh, token_uri=c["token_uri"],
                                client_id=c["client_id"], client_secret=c["client_secret"], scopes=SCOPES)
        if creds and not creds.valid and creds.refresh_token:
            try:
                creds.refresh(Request())  # fails if the token was granted fewer scopes
            except Exception:
                creds = None
        if creds and creds.valid:
            _creds = creds
            return creds
        if not interactive:
            return None
        if not secret:
            raise YTError("No GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET in .env (see the README).")
        flow = InstalledAppFlow.from_client_config(secret, SCOPES)
        creds = flow.run_local_server(port=0, prompt="consent select_account", open_browser=True)
        set_env("GOOGLE_REFRESH_TOKEN", creds.refresh_token)
        _creds = creds
    _cache.clear()
    _remember()  # outside the lock: it calls the API, which calls credentials()
    return creds


def service(name: str = "youtube"):
    """youtube (Data API v3) or youtubeAnalytics (v2), built once per sign-in."""
    creds = credentials()
    if not creds:
        raise YTError("Not connected to YouTube yet.")
    services = _thread_services()
    if name not in services:
        from googleapiclient.discovery import build

        version = "v3" if name == "youtube" else "v2"
        services[name] = build(name, version, credentials=creds, cache_discovery=False)
    return services[name]


def accounts() -> dict:
    return json.loads(ACCOUNTS.read_text()) if ACCOUNTS.exists() else {}


def _save_accounts(acc: dict) -> None:
    ACCOUNTS.write_text(json.dumps(acc, indent=2) + "\n")
    ACCOUNTS.chmod(0o600)


def _remember() -> None:
    """Save the active sign-in under its channel so it can be switched back to later."""
    refresh = read_env().get("GOOGLE_REFRESH_TOKEN")
    if not refresh:
        return
    ch = channel(fresh=True)
    acc = {k: v for k, v in accounts().items() if v["refresh"] != refresh}
    acc[ch["id"]] = {"title": ch["title"], "thumb": ch["thumb"], "refresh": refresh}
    _save_accounts(acc)


def _activate(refresh: str | None) -> None:
    """Make this refresh token the active one (GOOGLE_REFRESH_TOKEN), dropping cached sign-in + reads."""
    global _creds
    with _auth_lock:
        _creds = None
        set_env("GOOGLE_REFRESH_TOKEN", refresh)
    _cache.clear()


def switch(channel_id: str) -> None:
    acc = accounts()
    if channel_id not in acc:
        raise YTError("That channel isn't signed in here.")
    _activate(acc[channel_id]["refresh"])


def disconnect() -> None:
    """Sign out the active channel only; the next signed-in one (if any) becomes active."""
    refresh = read_env().get("GOOGLE_REFRESH_TOKEN")
    acc = {k: v for k, v in accounts().items() if v["refresh"] != refresh}
    _save_accounts(acc)
    _activate(next(iter(acc.values()))["refresh"] if acc else None)


# --channel names -> words in the YouTube channel title (Otis YouTube is uploaded by hand)
CHANNELS = {"tropical": "tropical", "cosmic": "cosmic", "code": "code"}


CATEGORY_IDS = {"film": "1", "entertainment": "24", "education": "27", "science": "28", "gaming": "20", "people": "22"}


def kit_category(text: str) -> str | None:
    """'category Entertainment' / 'Category: Education' / 'Shorts · Education · English' -> YouTube id."""
    m = re.search(r"category[:\s]+([a-z]+)", text, re.I)
    words = [m.group(1)] if m else re.findall(r"·\s*([A-Za-z]+)\s*(?=·|$)", text, re.M)
    return next((CATEGORY_IDS[w.lower()] for w in words if w.lower() in CATEGORY_IDS), None)


def default_channel(kit_channel: str, portrait: bool) -> str | None:
    """Where a video goes on YouTube (user's map 2026-11-29): Tropical Nik = Yoin 3D Shorts,
    Cosmic Nik = plane/space/true-story 3D Shorts, Code Nik = story and long videos, Otis = skip."""
    c = kit_channel.lower()
    if "otis" in c:
        return None
    for key in ("cosmic", "code"):
        if key in c:
            return key
    # ponytail: kits written before the split say "Tropical Nik" for true-story/space Shorts and
    # Yoin kits have no CHANNEL line; a new kit should name its channel (or pass --channel).
    if "tropical" in c:
        return "cosmic"
    return "tropical" if portrait else "code"


def use_channel(key: str) -> dict:
    """Switch the active sign-in to the channel whose title has CHANNELS[key]; returns it."""
    word = CHANNELS.get(key)
    if not word:
        raise YTError(f"Unknown channel {key!r}: use {', '.join(CHANNELS)}.")
    hit = next(((cid, a) for cid, a in accounts().items() if word in a["title"].lower()), None)
    if not hit:
        raise YTError(f"{key.title()} Nik isn't signed in yet: Connect YouTube with that channel first.")
    if read_env().get("GOOGLE_REFRESH_TOKEN") != hit[1]["refresh"]:
        switch(hit[0])
    return {"id": hit[0], **hit[1]}


def api_error(e) -> str:
    """Readable message from a googleapiclient HttpError."""
    try:
        err = json.loads(e.content.decode())["error"]
        reason = (err.get("errors") or [{}])[0].get("reason", "")
        return f"{err.get('message', '').strip()}" + (f" ({reason})" if reason else "")
    except Exception:
        return str(e)


# ---------- upload kits ----------

# "TITLE", "TAGS (topic first)", "TITLE (Shorts, 38 chars):", "TAGS: a, b" (inline body after the colon)
BARE_HEADER = re.compile(r"^([A-Z][A-Z0-9 /&-]{2,}?)\s*(\([^)]*\))?\s*(?::\s*(.*))?$")


def parse_kit(path: Path) -> dict[str, str]:
    """Split the kit into {'TITLE': body, ...}. Two formats are in use: '==== NAME (...) ===='
    headers, or (when a kit has none) bare all-caps lines like 'TITLE', 'TAGS (topic first)' or
    'TAGS: a, b'."""
    text = path.read_text().splitlines()
    fenced = any(re.match(r"^====.+====\s*$", l) for l in text)
    sections: dict[str, str] = {}
    name = None
    lines: list[str] = []
    for line in text:
        m = re.match(r"^====\s*(.+?)\s*====\s*$", line) if fenced else BARE_HEADER.match(line.strip())
        if m:
            if name:
                sections[name] = "\n".join(lines).strip()
            # "TITLE (pick one)" -> "TITLE", "NOTES FOR NIK (not for YouTube)" -> "NOTES FOR NIK"
            name = re.sub(r"\s*\(.*\)\s*$", "", m.group(1)).strip().upper()
            lines = [m.group(3)] if not fenced and m.group(3) else []
        elif name:
            lines.append(line)
    if name:
        sections[name] = "\n".join(lines).strip()
    return sections


def kit_titles(raw: str) -> list[str]:
    """One title per line. Kit notes are dropped: a leading "1. ", anything after "  +", "  (" or
    "<-", and "(...)" comment lines."""
    out = []
    for line in raw.splitlines():
        t = re.split(r"\s{2,}[+(]|\s*<-", re.sub(r"^\d+[.)]\s+", "", line.strip()))[0].strip()
        if t and not t.startswith("("):
            out.append(t)
    return out


def split_tags(raw) -> list[str]:
    items = raw if isinstance(raw, list) else str(raw or "").replace("\n", ",").split(",")
    return [t.strip() for t in items if str(t).strip()]


def fit_tags(raw) -> list[str]:
    """Tags kept in order until YouTube's 500-char budget is used. YouTube counts the
    commas between tags and wraps tags containing spaces in quotes."""
    tags, used = [], 0
    for t in split_tags(raw):
        cost = len(t) + (2 if " " in t else 0) + (1 if tags else 0)
        if used + cost > TAGS_MAX:
            break
        tags.append(t)
        used += cost
    return tags


def safe_text(s: str) -> str:
    """YouTube rejects < and > in titles and descriptions; keep things like <folder> readable."""
    return s.replace("<", "‹").replace(">", "›")


def record_path(slug: str, platform: str = "youtube") -> Path:
    """Upload records live in videos/<slug>/config/<platform>.json."""
    return VIDEOS / slug / "config" / f"{platform}.json"


def record_of(slug: str) -> dict | None:
    p = record_path(slug)
    return json.loads(p.read_text()) if p.exists() else None


def write_record(slug: str, record: dict) -> None:
    p = record_path(slug)
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(record, indent=2) + "\n")


_probe_cache: dict[str, tuple[float, dict]] = {}


def probe(video: Path) -> dict:
    key, mtime = str(video), video.stat().st_mtime
    hit = _probe_cache.get(key)
    if hit and hit[0] == mtime:
        return hit[1]
    info = {"width": None, "height": None, "duration": None}
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:format=duration", "-of", "json", str(video)],
            capture_output=True, text=True, check=True).stdout
        d = json.loads(out)
        s = (d.get("streams") or [{}])[0]
        info = {"width": s.get("width"), "height": s.get("height"),
                "duration": round(float(d.get("format", {}).get("duration") or 0), 2)}
    except Exception:
        pass
    _probe_cache[key] = (mtime, info)
    return info


def local_video(slug: str) -> dict | None:
    folder = VIDEOS / slug
    video, kit_path = folder / f"{slug}.mp4", folder / "upload.txt"
    if not (video.exists() and kit_path.exists()):
        return None
    kit = parse_kit(kit_path)
    # the CHANNEL: line sits above the first header in '====' kits, so read it off the raw text
    m = re.search(r"^CHANNEL:\s*(.+)$", kit_path.read_text(), re.M)
    kit_channel = m.group(1) if m else ""
    category = kit_category(kit.get("SETTINGS", "") + "\n" + kit.get("NOTES FOR NIK", ""))
    info = probe(video)
    portrait = bool(info["width"] and info["height"] and info["height"] > info["width"])
    thumbs = sorted(p.name for p in folder.glob("thumbnail*.png")) + sorted(p.name for p in folder.glob("thumbnail*.jpg"))
    return {
        "slug": slug,
        "video": video.name,
        "mtime": video.stat().st_mtime,
        "size": video.stat().st_size,
        "duration": info["duration"],
        "width": info["width"],
        "height": info["height"],
        "portrait": portrait,
        "thumbnails": thumbs,
        "titles": kit_titles(kit.get("TITLE", "")),
        "description": kit.get("DESCRIPTION", ""),
        "tags": split_tags(kit.get("TAGS", "")),
        "comment": kit.get("PINNED COMMENT", ""),
        "related": kit.get("RELATED VIDEO", ""),
        "thumbnotes": kit.get("THUMBNAILS", ""),
        "notes": kit.get("NOTES FOR NIK", ""),
        "igCaption": kit.get("INSTAGRAM / FACEBOOK CAPTION", ""),
        "categoryId": category,
        "channel": default_channel(kit_channel, portrait),
        "igAccount": "otis" if "otis" in (kit_channel + slug).lower() else "tropical",
        "needsLongLink": bool(PLACEHOLDER.search(kit.get("DESCRIPTION", "") + kit.get("PINNED COMMENT", ""))),
        "record": record_of(slug),
    }


def local_videos() -> list[dict]:
    out = []
    for folder in VIDEOS.iterdir() if VIDEOS.exists() else []:
        if folder.is_dir() and SLUG.fullmatch(folder.name):
            v = local_video(folder.name)
            if v:
                out.append(v)
    return sorted(out, key=lambda v: -v["mtime"])


def sections_of(slug: str) -> list[dict]:
    """Section start times from the HyperFrames build, for marking retention curves."""
    p = VIDEOS_SRC / slug / "build" / "sections.timeline.json"
    if not p.exists():
        return []
    try:
        return [{"id": s["id"], "start": s["start"], "duration": s.get("duration")} for s in json.loads(p.read_text())]
    except Exception:
        return []


# ---------- publish ----------

def check_fields(f: dict, slug: str) -> dict:
    """Validate and normalise what the user picked. Raises YTError with every problem."""
    problems = []
    title = safe_text(str(f.get("title") or "").strip())
    description = safe_text(str(f.get("description") or "").strip())
    comment = str(f.get("comment") or "").strip()
    if not title:
        problems.append("Title is empty.")
    if len(title) > TITLE_MAX:
        problems.append(f"Title is {len(title)} characters (max {TITLE_MAX}).")
    if len(description.encode()) > DESC_MAX:
        problems.append(f"Description is {len(description.encode())} bytes (max {DESC_MAX}).")
    # safe_text turned the placeholder's < > into ‹ ›, so look for either form
    if PLACEHOLDER.search(str(f.get("description") or "")) or re.search(r"‹\s*paste", description, re.I):
        problems.append("The description still has a ‹paste … link› placeholder: pick the long video's link.")
    privacy = f.get("privacy") or "private"
    if privacy not in {"private", "scheduled", "keep"}:
        problems.append("Visibility must be private, scheduled or keep.")
    publish_at = None
    if privacy == "scheduled":
        try:
            dt = datetime.fromisoformat(str(f.get("publishAt") or ""))
            if dt.tzinfo is None:
                dt = dt.astimezone()
            if dt <= datetime.now(timezone.utc) + timedelta(minutes=5):
                problems.append("The schedule time has to be in the future.")
            publish_at = dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            problems.append("Pick a date and time to schedule it.")
    mode = f.get("mode") or "insert"
    video_id = str(f.get("videoId") or "")
    if mode not in {"insert", "update"}:
        problems.append("Unknown mode.")
    if mode == "update" and not VIDEO_ID.fullmatch(video_id):
        problems.append("Pick which video on the channel to fill in.")
    if mode == "insert" and privacy == "keep":
        privacy = "private"
    thumb = f.get("thumbnail") or None
    if thumb and (Path(thumb).name != thumb or not (VIDEOS / slug / thumb).is_file()):
        problems.append("That thumbnail isn't in the video's folder.")
    playlist = str(f.get("playlist") or "")
    if playlist and not re.fullmatch(r"[\w-]{10,64}", playlist):
        problems.append("That playlist id looks wrong.")
    if problems:
        raise YTError(" ".join(problems))
    return {
        "mode": mode, "videoId": video_id or None, "title": title, "description": description,
        "tags": fit_tags(f.get("tags")), "comment": comment, "privacy": privacy, "publishAt": publish_at,
        "thumbnail": thumb, "playlist": playlist or None,
        "categoryId": str(f.get("categoryId") or (local_video(slug) or {}).get("categoryId") or load_config()["categoryId"]),
        "synthetic": bool(f.get("synthetic", False)), "madeForKids": False,
    }


def _resumable(request, progress) -> dict:
    from googleapiclient.errors import HttpError

    response, tries = None, 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                progress(status.progress())
            tries = 0
        except HttpError as e:
            if e.resp.status not in RETRY_STATUS:
                raise
            tries += 1
        except (ConnectionError, TimeoutError, OSError):
            tries += 1
        if tries:
            if tries > 8:
                raise YTError(f"Upload failed after {tries - 1} retries.")
            time.sleep(min(60, 2 ** tries) + random.random())
    progress(1.0)
    return response


def thumb_file(path: Path) -> Path:
    """thumbnails.set takes at most 2 MB; convert big PNGs to JPEG with macOS sips."""
    if path.stat().st_size <= THUMB_MAX:
        return path
    out = Path(tempfile.mkdtemp()) / (path.stem + ".jpg")
    for q in (90, 80, 70, 60):
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(q),
                        str(path), "--out", str(out)], capture_output=True, check=True)
        if out.stat().st_size <= THUMB_MAX:
            return out
    raise YTError(f"{path.name} is still over 2 MB as JPEG.")


def publish(slug: str, fields: dict, progress=lambda stage, p=None: None, force: bool = False) -> dict:
    """Upload (insert) or fill in (update) one video, then thumbnail + playlist.
    `fields` must come from check_fields(). Returns the saved youtube.json record."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    cfg = load_config()
    folder = VIDEOS / slug
    yt = service("youtube")
    snippet = {
        "title": fields["title"], "description": fields["description"], "tags": fields["tags"],
        "categoryId": fields.get("categoryId") or str(cfg["categoryId"]), "defaultLanguage": cfg["language"],
        "defaultAudioLanguage": cfg["language"],
    }
    status = {"selfDeclaredMadeForKids": False, "containsSyntheticMedia": fields["synthetic"]}
    if fields["privacy"] in {"private", "scheduled"}:
        status["privacyStatus"] = "private"
    if fields["publishAt"]:
        status["publishAt"] = fields["publishAt"]

    try:
        if fields["mode"] == "insert":
            prev = record_of(slug)
            if prev and prev.get("via") == "insert" and not force:
                raise YTError(f"Already uploaded as {prev['url']}. Fill in that video instead.")
            progress("upload", 0.0)
            media = MediaFileUpload(str(folder / f"{slug}.mp4"), mimetype="video/mp4",
                                    chunksize=8 * 1024 * 1024, resumable=True)
            req = yt.videos().insert(part="snippet,status", body={"snippet": snippet, "status": status},
                                     media_body=media, notifySubscribers=True)
            video = _resumable(req, lambda p: progress("upload", p))
        else:
            progress("update")
            # videos.update resets any status/snippet field it isn't sent, so merge over the current values
            cur = yt.videos().list(part="snippet,status", id=fields["videoId"]).execute().get("items")
            if not cur:
                raise YTError("That video isn't on the channel (or isn't yours).")
            cur_status = {k: v for k, v in cur[0]["status"].items()
                          if k in {"privacyStatus", "publishAt", "embeddable", "license", "publicStatsViewable",
                                   "selfDeclaredMadeForKids", "containsSyntheticMedia"}}
            if fields["privacy"] == "keep":
                status.pop("privacyStatus", None)
            elif fields["privacy"] == "private":
                cur_status.pop("publishAt", None)
            body = {"id": fields["videoId"], "snippet": {**cur[0]["snippet"], **snippet},
                    "status": {**cur_status, **status}}
            for k in ("thumbnails", "channelId", "channelTitle", "publishedAt", "localized", "liveBroadcastContent"):
                body["snippet"].pop(k, None)
            video = yt.videos().update(part="snippet,status", body=body).execute()
    except HttpError as e:
        raise YTError(api_error(e))

    vid = video["id"]
    record = {
        "videoId": vid,
        "url": f"https://youtu.be/{vid}",
        "studio": f"https://studio.youtube.com/video/{vid}/edit",
        "via": fields["mode"],
        "title": fields["title"],
        "uploadedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "privacy": video.get("status", {}).get("privacyStatus"),
        "publishAt": video.get("status", {}).get("publishAt"),
        "thumbnail": fields["thumbnail"],
        "playlist": fields["playlist"],
        "comment": fields["comment"],
        "warnings": [],
    }
    old = record_of(slug) or {}
    if old.get("videoId") == vid:
        record["commentId"] = old.get("commentId")
        record["firstUploadedAt"] = old.get("firstUploadedAt") or old.get("uploadedAt")
    # Save right away so a later failure can't lead to a double upload.
    write_record(slug, record)

    if fields["thumbnail"]:
        # A thumbnail set while YouTube is still processing gets overwritten by the auto frames when
        # processing ends, so wait for it first.
        # ponytail: 15 min cap; a longer encode keeps the auto frame (warned below), set it in Studio
        progress("processing")
        for _ in range(90):
            items = yt.videos().list(part="processingDetails", id=vid).execute().get("items") or [{}]
            if items[0].get("processingDetails", {}).get("processingStatus") in {"succeeded", "failed", "terminated"}:
                break
            time.sleep(10)
        else:
            record["warnings"].append("YouTube was still processing after 15 min; check the thumbnail in Studio.")
        progress("thumbnail")
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb_file(folder / fields["thumbnail"])))).execute()
        except HttpError as e:
            record["warnings"].append(f"Thumbnail not set: {api_error(e)}. Is the channel phone-verified?")
    if fields["playlist"]:
        progress("playlist")
        try:
            items = yt.playlistItems().list(part="snippet", playlistId=fields["playlist"], videoId=vid).execute()
            if not items.get("items"):
                yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": fields["playlist"],
                    "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        except HttpError as e:
            record["warnings"].append(f"Not added to the playlist: {api_error(e)}")
    write_record(slug, record)
    _cache.clear()
    return record


def post_comment(slug: str) -> dict:
    from googleapiclient.errors import HttpError

    rec = record_of(slug)
    if not rec:
        raise YTError("Upload or fill in the video first.")
    if rec.get("commentId"):
        raise YTError("Already commented.")
    text = rec.get("comment") or (local_video(slug) or {}).get("comment", "")
    if not text:
        raise YTError("There's no pinned comment for this video.")
    if PLACEHOLDER.search(text):
        raise YTError("The comment still has a <paste … link> placeholder.")
    try:
        res = service().commentThreads().insert(part="snippet", body={"snippet": {
            "videoId": rec["videoId"], "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()
    except HttpError as e:
        raise YTError(f"{api_error(e)}. Comments only work once the video is public.")
    rec["commentId"] = res["id"]
    write_record(slug, rec)
    return rec


# ---------- channel reads (cached) ----------

_cache: dict[str, tuple[float, object]] = {}
CACHE_TTL = 600  # analytics: YouTube only updates it about once a day
LIVE_TTL = 120   # live counters (subscribers, views): what Studio shows


def cached(key: str, fn, fresh: bool = False, ttl: int = CACHE_TTL):
    hit = _cache.get(key)
    if hit and not fresh and time.time() - hit[0] < ttl:
        return hit[1]
    val = fn()
    _cache[key] = (time.time(), val)
    return val


def _iso_seconds(d: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    dd, hh, mm, ss = (int(x or 0) for x in m.groups())
    return ((dd * 24 + hh) * 60 + mm) * 60 + ss


def channel(fresh: bool = False) -> dict:
    def get():
        items = service().channels().list(part="snippet,statistics,contentDetails", mine=True).execute().get("items")
        if not items:
            raise YTError("This Google account has no YouTube channel.")
        c = items[0]
        return {
            "id": c["id"], "title": c["snippet"]["title"], "handle": c["snippet"].get("customUrl"),
            "thumb": c["snippet"]["thumbnails"].get("default", {}).get("url"),
            "publishedAt": c["snippet"]["publishedAt"],
            "subscribers": int(c["statistics"].get("subscriberCount", 0)),
            "views": int(c["statistics"].get("viewCount", 0)),
            "videos": int(c["statistics"].get("videoCount", 0)),
            "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"],
        }
    return cached("channel", get, fresh, LIVE_TTL)


def channel_videos(limit: int = 50, fresh: bool = False) -> list[dict]:
    """The channel's latest uploads, any visibility, newest first."""
    def get():
        yt = service()
        ids, token = [], None
        while len(ids) < limit:
            res = yt.playlistItems().list(part="contentDetails", playlistId=channel(fresh)["uploads"],
                                          maxResults=min(50, limit - len(ids)), pageToken=token).execute()
            ids += [i["contentDetails"]["videoId"] for i in res.get("items", [])]
            token = res.get("nextPageToken")
            if not token:
                break
        out = []
        for i in range(0, len(ids), 50):
            res = yt.videos().list(part="snippet,status,contentDetails,statistics", id=",".join(ids[i:i + 50])).execute()
            for v in res.get("items", []):
                st = v.get("statistics", {})
                out.append({
                    "id": v["id"], "title": v["snippet"]["title"],
                    "publishedAt": v["snippet"].get("publishedAt"),
                    "thumb": (v["snippet"]["thumbnails"].get("medium") or v["snippet"]["thumbnails"].get("default", {})).get("url"),
                    "privacy": v["status"].get("privacyStatus"),
                    "publishAt": v["status"].get("publishAt"),
                    "uploadStatus": v["status"].get("uploadStatus"),
                    "duration": _iso_seconds(v["contentDetails"].get("duration")),
                    "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)),
                    "comments": int(st.get("commentCount", 0)),
                    "description": v["snippet"].get("description", ""), "tags": v["snippet"].get("tags", []),
                })
        order = {vid: n for n, vid in enumerate(ids)}
        return sorted(out, key=lambda v: order.get(v["id"], 1e9))
    return cached(f"videos:{limit}", get, fresh, LIVE_TTL)


def playlists(fresh: bool = False) -> list[dict]:
    def get():
        res = service().playlists().list(part="snippet,contentDetails,status", mine=True, maxResults=50).execute()
        return [{"id": p["id"], "title": p["snippet"]["title"], "count": p["contentDetails"]["itemCount"],
                 "privacy": p["status"]["privacyStatus"]} for p in res.get("items", [])]
    return cached("playlists", get, fresh)


def edit_snippet(video_id: str, **changes) -> dict:
    """Change title/description/tags of a video already on the channel. Sends only the
    snippet (merged over the current one), so privacy and schedule stay as they are."""
    yt = service()
    cur = yt.videos().list(part="snippet", id=video_id).execute().get("items")
    if not cur:
        raise YTError(f"{video_id} isn't on the channel (or isn't yours).")
    snippet = {**cur[0]["snippet"], **changes}
    for k in ("thumbnails", "channelId", "channelTitle", "publishedAt", "localized", "liveBroadcastContent"):
        snippet.pop(k, None)
    out = yt.videos().update(part="snippet", body={"id": video_id, "snippet": snippet}).execute()
    _cache.clear()
    return out


def ensure_playlist(title: str, description: str, privacy: str = "public", playlist_id: str = "") -> str:
    """The playlist's id: the given one, else one with this title, else a new one.
    Title/description are synced to what's passed."""
    yt = service()
    found = [p for p in playlists(fresh=True) if p["id"] == playlist_id or (not playlist_id and p["title"] == title)]
    body = {"snippet": {"title": title, "description": description, "defaultLanguage": load_config()["language"]},
            "status": {"privacyStatus": privacy}}
    if found:
        body["id"] = found[0]["id"]
        yt.playlists().update(part="snippet,status", body=body).execute()
    else:
        body["id"] = yt.playlists().insert(part="snippet,status", body=body).execute()["id"]
    _cache.clear()
    return body["id"]


def set_playlist_items(playlist_id: str, video_ids: list[str]) -> list[str]:
    """Put video_ids at the top of the playlist in this order. Adds missing ones, moves
    misplaced ones, never removes anything. Returns what it did."""
    yt = service()
    done = []
    for pos, vid in enumerate(video_ids):
        items, token = [], None
        while True:
            res = yt.playlistItems().list(part="snippet", playlistId=playlist_id, maxResults=50, pageToken=token).execute()
            items += res.get("items", [])
            token = res.get("nextPageToken")
            if not token:
                break
        hit = next((i for i in items if i["snippet"]["resourceId"]["videoId"] == vid), None)
        resource = {"kind": "youtube#video", "videoId": vid}
        if not hit:
            yt.playlistItems().insert(part="snippet", body={"snippet": {
                "playlistId": playlist_id, "resourceId": resource, "position": pos}}).execute()
            done.append(f"added {vid} at {pos + 1}")
        elif hit["snippet"]["position"] != pos:
            yt.playlistItems().update(part="snippet", body={"id": hit["id"], "snippet": {
                "playlistId": playlist_id, "resourceId": resource, "position": pos}}).execute()
            done.append(f"moved {vid} to {pos + 1}")
    _cache.clear()
    return done


def status() -> dict:
    out = {"client": bool(client_secret()), "connected": False, "channel": None, "error": None}
    try:
        if credentials():
            out["connected"] = True
            out["channel"] = channel()
            refresh = read_env().get("GOOGLE_REFRESH_TOKEN")
            if not any(a["refresh"] == refresh for a in accounts().values()):
                _remember()  # a sign-in from before multi-account
    except YTError as e:
        out["error"] = str(e)
    except Exception as e:  # network, revoked token, ...
        out["error"] = api_error(e) if hasattr(e, "content") else str(e)
    out["accounts"] = [{"id": k, "title": v["title"], "thumb": v["thumb"]} for k, v in accounts().items()]
    return out


# ---------- analytics ----------

def _report(**kw) -> list[dict]:
    res = service("youtubeAnalytics").reports().query(ids="channel==MINE", **kw).execute()
    cols = [c["name"] for c in res.get("columnHeaders", [])]
    return [dict(zip(cols, row)) for row in res.get("rows") or []]


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _title_score(remote: str, titles: list[str]) -> float:
    """100 for an exact kit title; else up to 60 for how much of the remote title's
    wording comes from one kit title (titles often get trimmed or reworded in Studio)."""
    r = _norm(remote)
    if not r:
        return 0
    best = 0.0
    rt = set(r.split())
    for t in titles:
        n = _norm(t)
        if n == r:
            return 100
        tt = set(n.split())
        score = 40 * len(rt & tt) / len(rt)
        if len(r) >= 12 and (n.startswith(r) or r.startswith(n)):
            score += 20
        best = max(best, score)
    return best


MATCH_MIN = 55


def match_channel(fresh: bool = False) -> dict[str, dict]:
    """slug -> the channel video it was uploaded as. youtube.json records win; other
    videos (uploaded by hand in Studio) are matched on title wording + exact length,
    one channel video per slug, best pairs first."""
    locs = local_videos()
    chan = channel_videos(fresh=fresh)
    by_id = {c["id"]: c for c in chan}
    out, taken = {}, set()
    for v in locs:
        rid = (v["record"] or {}).get("videoId")
        if rid:
            out[v["slug"]] = {"id": rid, "how": "record", "remote": by_id.get(rid)}
            taken.add(rid)
    pairs = []
    for v in locs:
        if v["slug"] in out:
            continue
        for c in chan:
            if c["id"] in taken:
                continue
            score = _title_score(c["title"], v["titles"])
            if v["duration"] and c["duration"]:
                gap = abs(v["duration"] - c["duration"])
                score += 40 if gap <= 1.5 else 20 if gap <= 3 else -50
            # Uploaded more than a day before this render existed: probably an older video
            if c.get("publishedAt"):
                pub = datetime.fromisoformat(c["publishedAt"].replace("Z", "+00:00")).timestamp()
                if pub < v["mtime"] - 86400:
                    score -= 20
            if score >= MATCH_MIN:
                pairs.append((score, v["slug"], c["id"]))
    for score, slug, cid in sorted(pairs, reverse=True):
        if slug in out or cid in taken:
            continue
        out[slug] = {"id": cid, "how": "matched", "score": round(score), "remote": by_id[cid]}
        taken.add(cid)
    return out


def slug_map() -> dict[str, str]:
    """videoId -> local slug (see match_channel)."""
    return {m["id"]: slug for slug, m in match_channel().items()}


def data_end(fresh: bool = False) -> date:
    """The last day YouTube Analytics has processed (it runs ~2-3 days behind). The day
    report only returns rows up to that day; a covered day with no views still has a row."""
    def get():
        today = date.today()
        rows = _report(startDate=(today - timedelta(days=14)).isoformat(), endDate=today.isoformat(),
                       metrics="views", dimensions="day", sort="day")
        return rows[-1]["day"] if rows else (today - timedelta(days=3)).isoformat()
    return date.fromisoformat(cached("dataEnd", get, fresh))


def insights(days: int = 28, fresh: bool = False) -> dict:
    """Analytics for the `days` up to the last processed day, plus YouTube's live counters
    (the numbers Studio shows) and what they have that Analytics doesn't yet."""
    def get():
        from googleapiclient.errors import HttpError

        ch = channel(fresh)
        last = data_end(fresh)
        end = last.isoformat()
        start = (last - timedelta(days=days - 1)).isoformat()
        prev_end = (last - timedelta(days=days)).isoformat()
        prev_start = (last - timedelta(days=2 * days - 1)).isoformat()
        life = ch["publishedAt"][:10]
        metrics = "views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost,likes,comments,shares"
        totals = (_report(startDate=start, endDate=end, metrics=metrics) or [{}])[0]
        prev = (_report(startDate=prev_start, endDate=prev_end, metrics=metrics) or [{}])[0]
        lifetime = (_report(startDate=life, endDate=end, metrics="views,subscribersGained,subscribersLost") or [{}])[0]
        daily = _report(startDate=start, endDate=end, metrics="views,estimatedMinutesWatched,subscribersGained",
                        dimensions="day", sort="day")
        per = _report(startDate=life, endDate=end, dimensions="video", sort="-views", maxResults=200,
                      metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                              "likes,comments,shares,subscribersGained")
        recent = {r["video"]: r for r in _report(startDate=start, endDate=end, dimensions="video", sort="-views",
                                                 maxResults=200, metrics="views")}
        impressions, note = {}, None
        try:
            for r in _report(startDate=life, endDate=end, dimensions="video", sort="-videoThumbnailImpressions",
                             maxResults=200, metrics="videoThumbnailImpressions,videoThumbnailImpressionsClickRate"):
                impressions[r["video"]] = r
        except HttpError as e:
            note = f"Impressions/CTR unavailable: {api_error(e)}"
        try:
            content = _report(startDate=start, endDate=end, dimensions="creatorContentType",
                              metrics="views,estimatedMinutesWatched")
        except HttpError:
            content = []

        meta = {v["id"]: v for v in channel_videos(fresh=fresh)}
        slugs = slug_map()
        by_id = {r["video"]: r for r in per}
        videos = []
        for vid in list(by_id) + [i for i in meta if i not in by_id]:
            r, m = by_id.get(vid, {}), meta.get(vid, {})
            imp = impressions.get(vid, {})
            analytics_views = r.get("views", 0)
            live_views = m.get("views", analytics_views)
            videos.append({
                "id": vid, "title": m.get("title", vid), "thumb": m.get("thumb"),
                "publishedAt": m.get("publishedAt"), "duration": m.get("duration"),
                "privacy": m.get("privacy"),
                "short": bool(m.get("duration")) and m["duration"] <= 180,
                # views/likes/comments: YouTube's live counters, same as Studio
                "views": live_views, "likes": m.get("likes", r.get("likes", 0)),
                "comments": m.get("comments", r.get("comments", 0)),
                "analyticsViews": analytics_views, "pendingViews": max(0, live_views - analytics_views),
                # the rest: Analytics, through dataEnd
                "recentViews": recent.get(vid, {}).get("views", 0),
                "watchMinutes": r.get("estimatedMinutesWatched", 0), "avgDuration": r.get("averageViewDuration", 0),
                "avgPercent": r.get("averageViewPercentage", 0), "shares": r.get("shares", 0),
                "subs": r.get("subscribersGained", 0),
                "impressions": imp.get("videoThumbnailImpressions"),
                "ctr": imp.get("videoThumbnailImpressionsClickRate"),
                "slug": slugs.get(vid),
            })
        net_life = lifetime.get("subscribersGained", 0) - lifetime.get("subscribersLost", 0)
        live = {
            "subscribers": ch["subscribers"], "views": ch["views"], "videos": ch["videos"],
            "pending": {
                "views": sum(v["pendingViews"] for v in videos),
                "subscribers": max(0, ch["subscribers"] - net_life),
                "top": [{"id": v["id"], "title": v["title"], "views": v["pendingViews"]}
                        for v in sorted(videos, key=lambda v: -v["pendingViews"])[:3] if v["pendingViews"] > 0],
            },
        }
        return {"channel": ch, "days": days, "start": start, "end": end, "dataEnd": end, "totals": totals,
                "previous": prev, "lifetime": lifetime, "live": live, "daily": daily, "content": content,
                "videos": videos, "note": note, "fetchedAt": time.time()}
    return cached(f"insights:{days}", get, fresh)


def video_insights(video_id: str, fresh: bool = False) -> dict:
    if not VIDEO_ID.fullmatch(video_id):
        raise YTError("Bad video id.")

    def get():
        from googleapiclient.errors import HttpError

        meta = next((v for v in channel_videos() if v["id"] == video_id), None)
        start = ((meta or {}).get("publishedAt") or channel()["publishedAt"])[:10]
        end = date.today().isoformat()
        flt = f"video=={video_id}"
        out = {"id": video_id, "meta": meta, "retention": [], "traffic": [], "daily": [], "sections": [], "slug": None}
        try:
            out["retention"] = _report(startDate=start, endDate=end, filters=flt, dimensions="elapsedVideoTimeRatio",
                                       metrics="audienceWatchRatio,relativeRetentionPerformance")
        except HttpError as e:
            out["retentionError"] = api_error(e)
        try:
            out["traffic"] = _report(startDate=start, endDate=end, filters=flt, dimensions="insightTrafficSourceType",
                                     metrics="views,estimatedMinutesWatched", sort="-views")
        except HttpError as e:
            out["trafficError"] = api_error(e)
        try:
            out["daily"] = _report(startDate=start, endDate=end, filters=flt, dimensions="day", sort="day",
                                   metrics="views")
        except HttpError:
            pass
        slug = slug_map().get(video_id)
        if slug:
            out["slug"] = slug
            out["sections"] = sections_of(slug)
        return out
    return cached(f"video:{video_id}", get, fresh)
