#!/usr/bin/env python3
"""Local playground for voice cloning: Qwen3-TTS Base (clone) and Chatterbox Multilingual.

    make playground          # or: uv run python src/tools/tts-playground/server.py

Everything runs in the project's uv env (.venv); only one MLX model is kept in
memory at a time.
Reference clips live in the shared voice library, src/assets/voices/ (see src/tools/voice/clone.py).
Live state (system stats, model loading, generation, audio chunks) streams to
the page over Server-Sent Events on /api/events.
"""

from __future__ import annotations

import os

# Every model is already in the Hugging Face cache. Without this, mlx-audio asks
# the Hub for updates on each load, which can stall for minutes on a slow link.
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import io
import json
import queue
import re
import sys
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import numpy as np
import soundfile as sf

import hub
import jobs
import postfx
import schema
import sysmon
import uploads

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "voice"))
from clone import transcribe  # noqa: E402  whisper transcript for uploaded clips (Qwen clone needs it)

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
OUT = jobs.OUT
REFS = schema.REFS

HOST = os.environ.get("TTS_HOST", "127.0.0.1")
PORT = int(os.environ.get("TTS_PORT", "8000"))
MAX_JSON = 200_000
MAX_REF = 25 * 1024 * 1024
MAX_UPLOAD = 200 * 1024 * 1024

TYPES = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml", ".json": "application/json",
    ".wav": "audio/wav", ".flac": "audio/flac", ".mp3": "audio/mpeg", ".png": "image/png",
    ".mp4": "video/mp4", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
}


def _inside(base: Path, rel: str) -> Path | None:
    target = (base / rel).resolve()
    try:
        target.relative_to(base.resolve())
    except ValueError:
        return None
    return target if target.is_file() else None


def _ref_info(path: Path) -> dict:
    try:
        info = sf.info(str(path))
        return {"name": path.name, "duration": round(info.duration, 2), "sr": info.samplerate,
                "channels": info.channels, "bytes": path.stat().st_size}
    except Exception:
        return {"name": path.name, "duration": None, "bytes": path.stat().st_size}


def _set_ref_lang(wav: Path, lang: str) -> None:
    """Store a voice's language in its sidecar; previews and Qwen's transcript follow it."""
    meta = schema.ref_meta(wav.name)
    meta["lang"] = lang
    wav.with_suffix(".json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")


def _clean_postfx(raw) -> tuple[dict, str | None]:
    if raw is not None and not isinstance(raw, dict):
        return {}, "Bad options."
    return schema.clean(schema.POSTFX_SCHEMA, postfx.resolve(raw or {}, saved=False))


def _take_ids(raw) -> list[str] | None:
    if not isinstance(raw, list) or not 1 <= len(raw) <= 2000:
        return None
    ids = list(dict.fromkeys(str(x) for x in raw))
    return ids if all(re.fullmatch(r"\w{1,40}", x) for x in ids) else None


def _validate_generate(body: dict) -> tuple[dict | None, str | None]:
    model = body.get("model")
    if model not in jobs.MODELS:
        return None, "Pick a model: " + ", ".join(m["name"] for m in jobs.MODELS.values()) + "."
    text = (body.get("text") or "").strip()
    if not text:
        return None, "Enter some text."
    if len(text) > schema.MAX_CHARS:
        return None, f"Keep the text under {schema.MAX_CHARS} characters."
    raw = body.get("params") or {}
    if not isinstance(raw, dict):
        return None, "Bad params."
    params, err = schema.clean(jobs.MODELS[model]["groups"], raw)
    if err:
        return None, err
    post, err = _clean_postfx(body.get("postfx"))
    if err:
        return None, f"Post-processing: {err}"
    label = str(body.get("label") or "")[:80]
    return {"model": model, "text": text, "params": params, "postfx": post, "label": label}, None


class Handler(BaseHTTPRequestHandler):
    server_version = "TTSPlayground/2"

    def log_message(self, fmt: str, *args) -> None:
        if "/api/events" in (self.path or ""):
            return
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    # --- responses ---------------------------------------------------------------
    def _json(self, code: int, body) -> None:
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _file(self, path: Path, download: bool = False) -> None:
        ctype = TYPES.get(path.suffix.lower(), "application/octet-stream")
        size = path.stat().st_size
        start, end = 0, size - 1
        rng = self.headers.get("Range")
        m = re.match(r"bytes=(\d*)-(\d*)", rng or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-store")
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{path.name}"')
        self.end_headers()
        with path.open("rb") as fh:
            fh.seek(start)
            remaining = end - start + 1
            while remaining > 0:
                block = fh.read(min(1 << 20, remaining))
                if not block:
                    break
                self.wfile.write(block)
                remaining -= len(block)

    def _body(self, limit: int = MAX_JSON) -> bytes | None:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > limit:
            return None
        return self.rfile.read(length)

    def _json_body(self) -> dict | None:
        raw = self._body()
        if raw is None:
            return {}
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            return None
        return body if isinstance(body, dict) else None

    # --- SSE -------------------------------------------------------------------------
    def _events(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()
        q = hub.subscribe()
        try:
            self.wfile.write(b"retry: 1500\n\n")
            cur = jobs.current()
            if cur:
                self.wfile.write(hub.encode("job", cur))
            self.wfile.flush()
            while True:
                try:
                    name, data = q.get(timeout=15)
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
                    continue
                self.wfile.write(hub.encode(name, data))
                # Drain whatever else is ready before flushing
                while True:
                    try:
                        name, data = q.get_nowait()
                    except queue.Empty:
                        break
                    self.wfile.write(hub.encode(name, data))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        finally:
            hub.unsubscribe(q)

    # --- GET -------------------------------------------------------------------------
    def do_GET(self) -> None:
        url = urlparse(self.path)
        path = unquote(url.path)
        qs = parse_qs(url.query)
        if path in {"/", "/index.html"}:
            self._file(STATIC / "index.html")
            return
        if path.startswith("/static/"):
            target = _inside(STATIC, path[len("/static/"):])
            if target:
                self._file(target)
                return
        if path == "/api/events":
            self._events()
            return
        if path == "/api/schema":
            self._json(200, schema.public_schema(jobs.MODELS) | {"settings": jobs.settings()})
            return
        if path == "/api/history":
            self._json(200, {"items": jobs.history()})
            return
        if path == "/api/voices":
            self._json(200, {"voices": jobs.catalog()})
            return
        if path == "/api/previews":
            self._json(200, jobs.previews_status())
            return
        if path == "/api/refs":
            refs = [_ref_info(REFS / n) for n in schema.ref_clips()]
            self._json(200, {"refs": refs})
            return
        if path.startswith("/out/previews/"):
            target = _inside(OUT / "previews", Path(path).name)
            if target and target.suffix == ".wav":
                self._file(target)
                return
        if path.startswith("/out/"):
            target = _inside(OUT, Path(path).name)
            if target and target.suffix in {".wav", ".flac", ".mp3"}:
                self._file(target, download="dl" in qs)
                return
        if path.startswith("/yt-media/"):
            target = uploads.media_path(path[len("/yt-media/"):])
            if target:
                self._file(target)
                return
        res = uploads.handle_get(path, qs)
        if res:
            self._json(*res)
            return
        if path.startswith("/refs/"):
            target = _inside(REFS, Path(path).name)
            if target and target.suffix == ".wav":
                self._file(target)
                return
        self.send_error(404)

    # --- POST ------------------------------------------------------------------------
    def do_POST(self) -> None:
        url = urlparse(self.path)
        path = url.path
        if path == "/api/refs":
            self._upload_ref(parse_qs(url.query))
            return
        if path == "/api/upload-take":
            data = self._body(MAX_UPLOAD)
            if data is None:
                self._json(400, {"error": "Send an audio or video file under 200 MB."})
                return
            name = (parse_qs(url.query).get("name") or ["upload"])[0][:80]
            import tempfile

            with tempfile.TemporaryDirectory() as td:
                src = Path(td) / "in"
                src.write_bytes(data)
                try:
                    rec = jobs.add_upload(src, name)
                except Exception as exc:
                    self._json(400, {"error": f"Could not read that file: {exc}"})
                    return
            self._json(200, {"take": rec})
            return

        body = self._json_body()
        if body is None:
            self._json(400, {"error": "Bad request."})
            return

        res = uploads.handle_post(path, body)
        if res:
            self._json(*res)
            return

        m = re.fullmatch(r"/api/refs/([^/]+)/lang", path)
        if m:
            target = _inside(REFS, Path(m.group(1)).name)
            if not (target and target.suffix == ".wav" and target.is_file()) or body.get("lang") not in ("en", "hi"):
                self._json(400, {"error": "Unknown voice or language."})
                return
            _set_ref_lang(target, body["lang"])
            jobs.delete_previews(target.name)
            self._json(200, {"lang": body["lang"]})
            return

        if path == "/api/generate":
            job, err = _validate_generate(body)
            if err:
                self._json(400, {"error": err})
                return
            queued = jobs.submit("generate", **job)
            self._json(202, {"id": queued["id"]})
            return

        if path == "/api/compare":
            runs = body.get("runs") or []
            if not isinstance(runs, list) or not 1 <= len(runs) <= 6:
                self._json(400, {"error": "Send 1 to 6 runs."})
                return
            checked = []
            for run in runs:
                job, err = _validate_generate({"text": body.get("text"), "postfx": body.get("postfx"), **run})
                if err:
                    self._json(400, {"error": f"{run.get('model')}: {err}"})
                    return
                checked.append(job)
            group = uuid.uuid4().hex[:8]
            ids = [jobs.submit("generate", group=group, **job)["id"] for job in checked]
            self._json(202, {"group": group, "ids": ids})
            return

        if path == "/api/preview":
            mid, voice = str(body.get("model") or ""), str(body.get("voice") or "")
            cat = jobs.catalog()
            entry = cat.get(mid)
            hit = entry and next((v for v in entry["voices"] if v["id"] == voice), None)
            if not hit:
                self._json(400, {"error": "Unknown model or voice."})
                return
            if hit.get("preview"):
                self._json(200, {"url": hit["preview"]})
                return
            self._json(202, jobs.request_previews([mid], [voice]))
            return

        if path == "/api/previews/build":
            models = body.get("models")
            if models is not None and (not isinstance(models, list) or any(m not in jobs.MODELS for m in models)):
                self._json(400, {"error": "Unknown model."})
                return
            self._json(202, jobs.request_previews(models, None, bool(body.get("force"))))
            return

        if path == "/api/cancel":
            self._json(200, jobs.cancel(body.get("id"), bool(body.get("clear"))))
            return

        m = re.fullmatch(r"/api/models/([\w-]+)/(load|unload)", path)
        if m:
            mid, action = m.groups()
            if mid not in jobs.MODELS:
                self._json(404, {"error": "Unknown model."})
                return
            job = jobs.submit(action, model=mid)
            self._json(202, {"id": job["id"]})
            return

        if path == "/api/settings":
            self._json(200, jobs.save_settings(body))
            jobs.publish_models(True)
            return

        # Process saved takes later: repair, clean-up, level. Queued on the worker;
        # progress arrives as "job" events and results as history "updated" events.
        # /api/postfx is the older one-take form ({id, postfx}).
        if path in {"/api/process", "/api/postfx"}:
            ids = _take_ids(body.get("ids") if path == "/api/process" else [body.get("id")])
            if not ids:
                self._json(400, {"error": "Pick at least one take."})
                return
            post, err = _clean_postfx(body.get("postfx"))
            if err:
                self._json(400, {"error": err})
                return
            known = {r["id"] for r in jobs.history(100000)}
            ids = [i for i in ids if i in known]
            if not ids:
                self._json(404, {"error": "Those takes no longer exist."})
                return
            label = f"Process · {len(ids)} take{'s' if len(ids) != 1 else ''}"
            job = jobs.submit("process", ids=ids, postfx=post, label=label)
            self._json(202, {"id": job["id"], "ids": ids})
            return

        if path == "/api/history/delete":
            ids = _take_ids(body.get("ids"))
            if not ids:
                self._json(400, {"error": "Pick at least one take."})
                return
            removed = jobs.delete_history_many(ids)
            self._json(200, {"deleted": len(removed), "ids": removed})
            return

        self.send_error(404)

    def _upload_ref(self, qs: dict) -> None:
        name = schema.safe_ref_name((qs.get("name") or ["ref"])[0])
        raw = self._body(MAX_REF)
        if raw is None:
            self._json(400, {"error": "Send a wav file under 25 MB."})
            return
        try:
            audio, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
        except Exception:
            self._json(400, {"error": "That file is not a readable wav/flac/ogg."})
            return
        audio = audio.mean(axis=1)
        if len(audio) < sr * 1:
            self._json(400, {"error": "The clip is under 1 second."})
            return
        peak = float(np.max(np.abs(audio))) or 1.0
        audio = audio * min(1.0, 0.95 / peak) if peak > 1.0 else audio
        REFS.mkdir(parents=True, exist_ok=True)
        dest = REFS / name
        sf.write(str(dest), audio, sr, subtype="PCM_16")
        lang = "hi" if (qs.get("lang") or [""])[0] == "hi" else "en"
        _set_ref_lang(dest, lang)
        model = (qs.get("model") or [""])[0]
        txt = dest.with_suffix(".txt")
        txt.unlink(missing_ok=True)
        def after_save() -> None:
            try:
                if lang == "en":  # small.en can't transcribe Hindi; Hindi voices clone without one
                    txt.write_text(transcribe(dest) + "\n")
            finally:
                jobs.delete_previews(name)
                if model in schema.VOICE_FIELD:
                    jobs.request_previews([model], [name], force=True)

        threading.Thread(target=after_save, daemon=True).start()
        self._json(201, _ref_info(dest))

    def do_DELETE(self) -> None:
        path = unquote(urlparse(self.path).path)
        m = re.fullmatch(r"/api/history/(\w+)", path)
        if m:
            ok = jobs.delete_history(m.group(1))
            self._json(200 if ok else 404, {"deleted": ok})
            return
        m = re.fullmatch(r"/api/refs/([^/]+)", path)
        if m:
            target = _inside(REFS, Path(m.group(1)).name)
            if target and target.suffix == ".wav":
                target.unlink()
                target.with_suffix(".txt").unlink(missing_ok=True)
                target.with_suffix(".json").unlink(missing_ok=True)
                jobs.delete_previews(target.name)
                self._json(200, {"deleted": True})
                return
            self._json(404, {"deleted": False})
            return
        self.send_error(404)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # The History tab fetches many clips at once; the default backlog of 5 resets them
    request_queue_size = 64


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sysmon.start()
    jobs.start()
    server = Server((HOST, PORT), Handler)
    print(f"TTS playground at http://{HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
