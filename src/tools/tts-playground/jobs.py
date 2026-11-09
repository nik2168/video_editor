"""One worker thread runs every load, unload and generation in order.

Keeping all model work on a single thread means the MLX model is only ever
touched from one place, and a queue of compare runs needs no extra locking.
"""

from __future__ import annotations

import base64
import json
import queue
import shutil
import random
import re
import threading
import time
import traceback
import uuid
from pathlib import Path

import numpy as np
import psutil
import soundfile as sf

import hub
import postfx
import schema
from engines import mlx_engine

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
HISTORY = OUT / "history.jsonl"
RATES = OUT / ".speech_rates.json"
SETTINGS = OUT / ".settings.json"
PROC_STATS = OUT / ".process_stats.json"

MODELS = schema.build_models()
DEFAULT_SETTINGS = {"warmup": True}
GROUP_CHARS = {"qwen-clone": 220, "chatterbox-ml": 300, "ming": 220, "kokoro": 1}  # kokoro: one sentence per call
HARD_CHARS = {"qwen-clone": 1200, "chatterbox-ml": 400, "ming": 1200, "kokoro": 400}
DEFAULT_CPS = {"qwen-clone": 14.0, "chatterbox-ml": 12.0, "ming": 14.0, "kokoro": 15.0}

_tasks: queue.Queue = queue.Queue()
_pending: list[dict] = []  # mirror of the queue for the UI
_pending_lock = threading.Lock()
_current: dict | None = None
_cancel = threading.Event()
_state_lock = threading.Lock()
# history.jsonl is appended and rewritten by the worker (takes, processing) and by
# HTTP threads (deletes), so every read-modify-write holds this
_history_lock = threading.RLock()

model_state: dict[str, dict] = {}
_model_throttle = hub.Throttle(0.08)
_job_throttle = hub.Throttle(0.1)


# --- persistence -------------------------------------------------------------

def _read_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def settings() -> dict:
    return DEFAULT_SETTINGS | _read_json(SETTINGS, {})


def save_settings(values: dict) -> dict:
    merged = settings() | {k: bool(v) for k, v in values.items() if k in DEFAULT_SETTINGS}
    OUT.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps(merged))
    return merged


def rates() -> dict:
    return _read_json(RATES, {})


def _rate_key(model: str, p: dict) -> str:
    if model == "qwen-clone":
        return f"qwen-clone:{p.get('ref')}"
    return f"{model}:{p.get('ref') or 'default'}"


def chars_per_second(model: str, p: dict) -> float:
    r = rates()
    cps = r.get(_rate_key(model, p)) or r.get(model) or DEFAULT_CPS[model]
    return cps


def _learn_rate(model: str, p: dict, chars: int, speech_s: float) -> None:
    if speech_s < 1 or chars < 20:
        return
    cps = chars / speech_s
    r = rates()
    for key in (_rate_key(model, p), model):
        old = r.get(key)
        r[key] = round(cps if old is None else old * 0.6 + cps * 0.4, 3)
    RATES.write_text(json.dumps(r, indent=1))


def history(limit: int = 300) -> list[dict]:
    with _history_lock:
        if not HISTORY.is_file():
            return []
        lines = HISTORY.read_text().splitlines()
    items = []
    for line in lines:
        try:
            items.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return list(reversed(items))[:limit]


def find_take(job_id: str) -> dict | None:
    return next((r for r in history(100000) if r.get("id") == job_id), None)


def _append_history(rec: dict) -> None:
    with _history_lock, HISTORY.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


def add_upload(src: Path, name: str) -> dict:
    """Decode any audio/video file to a mono float wav and add it to History as a take to clean up."""
    tid = uuid.uuid4().hex[:10]
    raw = OUT / f"upload-{tid}.raw.wav"
    postfx._ffmpeg(["-y", "-i", str(src), "-vn", "-ac", "1", "-c:a", "pcm_f32le", str(raw)])
    info = sf.info(str(raw))
    final = OUT / f"upload-{tid}.wav"
    shutil.copyfile(raw, final)
    rec = {"id": tid, "group": None, "created": time.time(), "model": "upload", "model_name": "Uploaded audio",
           "text": name, "params": {}, "postfx": {}, "seed": None, "sr": info.samplerate, "duration": info.duration,
           "metrics": {}, "files": {"raw": raw.name, "final": final.name}, "post": None, "label": name}
    _append_history(rec)
    hub.publish("history", {"added": rec})
    return rec


def _rewrite_history(items_oldest_first: list[dict]) -> None:
    # Write a sibling and swap it in, so a crash mid-write never truncates history
    tmp = HISTORY.with_suffix(".jsonl.tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in items_oldest_first))
    tmp.replace(HISTORY)


def delete_history_many(ids: list[str]) -> list[str]:
    """Delete takes and all their files (raw, final, cached repairs). Returns the ids removed."""
    want = set(ids)
    with _history_lock:
        items = list(reversed(history(100000)))
        gone = [r for r in items if r.get("id") in want]
        if not gone:
            return []
        _rewrite_history([r for r in items if r.get("id") not in want])
    for rec in gone:
        for name in (rec.get("files") or {}).values():
            if name:
                (OUT / Path(name).name).unlink(missing_ok=True)
    removed = [r["id"] for r in gone]
    hub.publish("history", {"deleted_many": removed})
    return removed


def delete_history(job_id: str) -> bool:
    return bool(delete_history_many([job_id]))


def update_history(job_id: str, fields: dict) -> dict | None:
    with _history_lock:
        items = list(reversed(history(100000)))
        hit = None
        for r in items:
            if r.get("id") == job_id:
                r.update(fields)
                hit = r
        if hit:
            _rewrite_history(items)
    return hit


# --- model state -------------------------------------------------------------------

def _disk_bytes(mid: str) -> int:
    return sum(mlx_engine.repo_bytes(r) or 0 for r in MODELS[mid]["repos"])


def _init_models() -> None:
    for mid, spec in MODELS.items():
        last = mlx_engine.last_load(mid)
        cached = mlx_engine.cached(spec["repos"])
        model_state[mid] = {
            "id": mid, "status": "unloaded" if cached else "missing", "stage": "", "pct": 0.0,
            "detail": {}, "started": None, "disk_bytes": _disk_bytes(mid), "last_load": last,
            "error": None,
        }


def publish_models(force: bool = False) -> None:
    if not _model_throttle.ready(force):
        return
    with _state_lock:
        snap = {k: dict(v) for k, v in model_state.items()}
    now = time.time()
    for v in snap.values():
        if v["started"] and v["status"] == "loading":
            v["elapsed"] = round(now - v["started"], 2)
    hub.publish("models", {"models": snap, "mlx_loaded": mlx_engine.loaded_key(),
                           "settings": settings(), "rates": rates()})


def _set_model(mid: str, force: bool = False, **fields) -> None:
    with _state_lock:
        model_state[mid].update(fields)
    publish_models(force)


def _reporter(mid: str, job: dict | None = None):
    def report(stage: str, pct: float, detail: dict) -> None:
        with _state_lock:
            st = model_state[mid]
            changed = st["stage"] != stage
            st.update(stage=stage, pct=round(float(pct), 2), detail=_jsonable(detail))
        publish_models(force=changed)
        if job is not None:
            _job_update(job, stage="load", load={"stage": stage, "pct": round(float(pct), 1),
                                                   "detail": _jsonable(detail)}, force=changed)
    return report


def _jsonable(d: dict) -> dict:
    out = {}
    for k, v in (d or {}).items():
        if isinstance(v, (np.floating, np.integer)):
            v = v.item()
        if isinstance(v, float):
            v = round(v, 3)
        out[k] = v
    return out


def _ensure_loaded(mid: str, job: dict | None = None, params: dict | None = None) -> float:
    """Load mid if needed. Returns seconds spent loading (0 if it was ready)."""
    st = model_state[mid]
    repos = schema.repos_for(MODELS, mid, params)
    if mlx_engine.loaded_key() == mid and mlx_engine.S.repo == repos[0]:
        return 0.0

    prev = mlx_engine.loaded_key()
    if prev:
        _set_model(prev, True, status="unloading", stage="unloading", pct=0,
                   detail={"freeing": mlx_engine.active_bytes()})
        if job:
            _job_update(job, stage="load", load={"stage": "unloading", "pct": 0,
                                                   "detail": {"model": prev}}, force=True)
        freed = mlx_engine.unload()
        _set_model(prev, True, status="unloaded", stage="", pct=0, detail={"freed": freed})

    t0 = time.time()
    _set_model(mid, True, status="loading", stage="init", pct=0, started=t0, error=None, detail={})
    try:
        mlx_engine.load(mid, repos, _reporter(mid, job), warmup=settings()["warmup"])
    except Exception as exc:
        _set_model(mid, True, status="error", error=str(exc), started=None)
        raise
    last = mlx_engine.last_load(mid)
    _set_model(mid, True, status="ready", stage="ready", pct=100, started=None, last_load=last)
    return time.time() - t0


def _unload(mid: str) -> None:
    if mlx_engine.loaded_key() == mid:
        _set_model(mid, True, status="unloading", stage="unloading", pct=0,
                   detail={"freeing": mlx_engine.active_bytes()})
        freed = mlx_engine.unload()
        _set_model(mid, True, status="unloaded", stage="", pct=0, detail={"freed": freed})


# --- text ---------------------------------------------------------------------------------

_SENT = re.compile(r"(?<=[.!?…।])[\"'”’)\]]*\s+")


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    text = re.sub(r"[  ]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return "\n".join(line.strip() for line in text.split("\n")).strip()


def _group(sentences: list[str], limit: int) -> list[str]:
    out, cur = [], ""
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        if cur and len(cur) + 1 + len(s) > limit:
            out.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}" if cur else s
    if cur:
        out.append(cur)
    return out


def split_text(model: str, text: str, mode: str) -> tuple[list[str], str | None]:
    hard = HARD_CHARS[model]
    note = None
    paragraphs = [p for p in re.split(r"\n+", text) if p.strip()]
    if mode == "none":
        whole = " ".join(text.split())
        if len(whole) <= hard:
            return [whole], None
        note = f"Text is over {hard} characters, so it was split by sentence to stay inside the model's window."
        mode = "sentence"
    if mode == "paragraph":
        segs = []
        for p in paragraphs:
            segs += [p] if len(p) <= hard else _group(_SENT.split(p), GROUP_CHARS[model])
        return segs, note
    sentences = [s for p in paragraphs for s in _SENT.split(p)]
    return _group(sentences, GROUP_CHARS[model]), note


# --- jobs ---------------------------------------------------------------------------------

def _publish_queue() -> None:
    with _pending_lock:
        items = [{k: j[k] for k in ("id", "kind", "model", "group", "label", "ids") if k in j} for j in _pending]
    hub.publish("queue", {"items": items})


def _job_public(job: dict) -> dict:
    keys = ("id", "group", "kind", "model", "status", "stage", "pct", "pct_estimated", "segments", "load",
            "metrics", "error", "file", "raw", "note", "created", "started", "sr", "seed", "label",
            "text", "word_spans", "post", "postfx", "ids", "step", "take", "takes", "current_id", "done_ids")
    return {k: job.get(k) for k in keys if k in job}


def _job_update(job: dict, force: bool = False, **fields) -> None:
    job.update(fields)
    if job.get("started"):
        job.setdefault("metrics", {})["elapsed"] = round(time.time() - job["started"], 2)
    if _job_throttle.ready(force):
        hub.publish("job", _job_public(job))


def submit(kind: str, **fields) -> dict:
    job = {"id": uuid.uuid4().hex[:10], "kind": kind, "status": "queued", "stage": "queued", "pct": 0.0,
           "created": time.time(), **fields}
    with _pending_lock:
        _pending.append(job)
    _tasks.put(job)
    _publish_queue()
    return job


def cancel(job_id: str | None = None, clear_queue: bool = False) -> dict:
    removed = 0
    with _pending_lock:
        if clear_queue:
            removed = len(_pending)
            for j in _pending:
                j["cancelled"] = True
            _pending.clear()
        elif job_id and any(j["id"] == job_id for j in _pending):
            for j in _pending:
                if j["id"] == job_id:
                    j["cancelled"] = True
            _pending[:] = [j for j in _pending if j["id"] != job_id]
            removed = 1
    cur = _current
    stopped = False
    if cur and (job_id in (None, cur["id"]) or clear_queue):
        _cancel.set()
        stopped = True
    _publish_queue()
    return {"stopped": stopped, "removed": removed}


def current() -> dict | None:
    return _job_public(_current) if _current else None


def _run_generate(job: dict) -> None:
    mid, p = job["model"], job["params"]
    text = normalize_text(job["text"])
    job["text"] = text
    if "seed" in p and p["seed"] is None:
        p["seed"] = random.randrange(2**31)
    job["seed"] = p.get("seed")
    metrics = job.setdefault("metrics", {})
    _job_update(job, True, status="running", stage="load", started=time.time())

    load_s = _ensure_loaded(mid, job, p)
    metrics["load_s"] = round(load_s, 2)
    metrics["repo"] = mlx_engine.S.repo
    swap0 = psutil.swap_memory().used
    t_gen = time.time()
    _job_update(job, True, stage="normalize", load=None)

    chunks: list[np.ndarray] = []
    total = {"samples": 0, "speech": 0, "tokens": 0, "chunks": 0, "peak_gb": 0.0}
    sr_box = {"sr": MODELS[mid]["sample_rate"]}
    seg_audio = {"i": -1, "samples": 0, "expected": 1.0}
    cps = chars_per_second(mid, p)
    plan = {"n": 1}

    def push_chunk(seg: int, audio: np.ndarray, info: dict) -> None:
        if _cancel.is_set():
            return
        sr = sr_box["sr"]
        start = total["samples"]
        chunks.append(audio)
        total["samples"] += len(audio)
        total["chunks"] += 1
        silence = bool(info.get("silence"))
        if not silence:
            total["speech"] += len(audio)
            total["tokens"] += int(info.get("tokens") or 0)
            total["peak_gb"] = max(total["peak_gb"], float(info.get("peak_gb") or 0))
        now = time.time()
        if "ttfa" not in metrics and not silence:
            metrics["ttfa"] = round(now - t_gen, 3)
        gen_s = now - t_gen
        audio_s = total["samples"] / sr
        if seg != seg_audio["i"]:
            seg_audio.update(i=seg, samples=0, expected=max(0.6, len(job["segments_text"][seg]) / cps))
        if not silence:
            seg_audio["samples"] += len(audio)
        within = 1.0 if info.get("final") or silence else min(0.97, seg_audio["samples"] / sr / seg_audio["expected"])
        pct = 90 * (seg + within) / max(plan["n"], 1)
        metrics.update(
            audio_s=round(audio_s, 3), gen_s=round(gen_s, 3), chunks=total["chunks"],
            speed=round(audio_s / gen_s, 3) if gen_s > 0 else None,
            tokens=total["tokens"] or None,
            tok_s=round(total["tokens"] / gen_s, 1) if total["tokens"] and gen_s > 0 else None,
            peak_gb=round(total["peak_gb"], 3) or None,
        )
        sw = psutil.swap_memory().used
        metrics["swap_gb"] = round(sw / 2**30, 2)
        metrics["swap_grew_gb"] = round(max(metrics.get("swap_grew_gb", 0.0), (sw - swap0) / 2**30), 2)
        pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
        hub.publish("chunk", {
            "job": job["id"], "seq": total["chunks"] - 1, "seg": seg, "sr": sr, "start": start, "n": len(audio),
            "pcm": base64.b64encode(pcm).decode(), "silence": silence,
            "t": round(gen_s, 3), "audio_s": round(audio_s, 3), "tokens": int(info.get("tokens") or 0),
            "chunk_speed": round(len(audio) / sr / info["proc_s"], 2) if info.get("proc_s") else None,
        })
        _job_update(job, stage="generate", pct=round(pct, 2),
                    segments={"done": seg + (1 if info.get("final") else 0), "total": plan["n"],
                              "current": seg},
                    force=total["chunks"] == 1)

    segs, note = split_text(mid, text, p.get("split", "sentence"))
    job["segments_text"] = segs
    plan["n"] = len(segs)
    _job_update(job, True, stage="split", note=note, pct_estimated=True,
                segments={"done": 0, "total": len(segs), "current": 0, "chars": [len(s) for s in segs]})
    ref_path = str(schema.REFS / p["ref"]) if p.get("ref") else None
    if mid in ("qwen-clone", "ming") and p.get("ref") and not p.get("ref_text"):
        p = {**p, "ref_text": schema.ref_text(p["ref"])}
    model = mlx_engine.S.model

    def on_segment(i: int, seg: str) -> None:
        _job_update(job, True, stage="generate",
                    segments={"done": i, "total": len(segs), "current": i})

    sr_box["sr"] = mlx_engine.generate(mid, model, segs, p, ref_path, push_chunk, on_segment, _cancel.is_set)

    if _cancel.is_set():
        raise mlx_engine.Cancelled()
    _job_update(job, True, segments={"done": plan["n"], "total": plan["n"], "current": plan["n"] - 1})
    if not chunks:
        raise RuntimeError("The model returned no audio.")
    sr = sr_box["sr"]
    _job_update(job, True, stage="join", pct=91, sr=sr)
    audio = np.concatenate(chunks).astype(np.float32)
    raw_name = f"{mid}-{job['id']}.raw.wav"
    sf.write(str(OUT / raw_name), audio, sr, subtype="FLOAT")
    job["raw"] = raw_name
    gen_s = time.time() - t_gen
    _learn_rate(mid, p, len(text), total["speech"] / sr)

    _job_update(job, True, stage="postfx", pct=94)
    cache: dict = {}
    post, job["postfx"], note = _postfx_for_new_take(job, OUT / raw_name, OUT / f"{mid}-{job['id']}", cache)
    if note:
        job["note"] = f"{job['note']} {note}" if job.get("note") else note
    metrics.update(audio_s=round(len(audio) / sr, 3), gen_s=round(gen_s, 3),
                   speed=round(len(audio) / sr / gen_s, 3) if gen_s else None)
    job["file"] = post["file"]
    job["post"] = post
    rec = {
        "id": job["id"], "group": job.get("group"), "created": job["created"], "model": mid,
        "model_name": MODELS[mid]["name"], "text": text, "params": p, "postfx": job["postfx"],
        "seed": job.get("seed"), "sr": sr, "duration": post["duration"], "metrics": metrics,
        "files": {**cache, "raw": raw_name, "final": post["file"]}, "post": post,
        "label": job.get("label"),
    }
    _append_history(rec)
    _job_update(job, True, status="done", stage="saved", pct=100)
    hub.publish("history", {"added": rec})


# --- preview library ------------------------------------------------------------
# One short, loudness-matched sample per voice per model, so every voice can be
# auditioned instantly. The version tag lets a change of text or processing
# regenerate them without touching anything else in out/previews.

PREVIEWS = OUT / "previews"
PREVIEW_VERSION = "v2"
PREVIEW_ORDER = ["chatterbox-ml", "qwen-clone", "ming", "kokoro"]  # each model loads once
PREVIEW_TEXT = {
    "en": "Hi there! This is a quick sample of my voice, so you can hear how I sound before you choose me.",
    "es": "¡Hola! Esta es una muestra rápida de mi voz, para que escuches cómo sueno antes de elegirme.",
    "fr-fr": "Bonjour ! Voici un court extrait de ma voix, pour que vous entendiez comment je sonne.",
    "it": "Ciao! Questo è un breve esempio della mia voce, così puoi sentire come suono prima di scegliermi.",
    "pt-br": "Olá! Esta é uma amostra rápida da minha voz, para você ouvir como eu soo antes de me escolher.",
    "hi": "नमस्ते! यह मेरी आवाज़ का एक छोटा सा नमूना है, ताकि आप सुन सकें कि मेरी आवाज़ कैसी है।",
    "ja": "こんにちは。これは私の声の短いサンプルです。選ぶ前に、どんな声か聞いてみてください。",
    "cmn": "你好！这是我声音的简短示例，选择之前先听听我的声音吧。",
}
PREVIEW_POSTFX = {"enabled": True, "trim": True, "trim_db": -50, "pad_ms": 60, "fade_in_ms": 5, "fade_out_ms": 30,
                  "normalize": "lufs", "lufs": "-18", "peak_db": -1, "format": "wav", "sample_rate": "24000"}
_preview_lock = threading.Lock()
_preview_state = {"running": False, "done": 0, "total": 0, "current": None, "errors": []}


def _slug(voice: str) -> str:
    stem = Path(voice).stem if voice else "builtin"
    return re.sub(r"[^A-Za-z0-9_-]+", "-", stem) or "builtin"


def preview_file(model: str, voice: str) -> Path:
    return PREVIEWS / f"{model}-{_slug(voice)}-{PREVIEW_VERSION}.wav"


def preview_url(model: str, voice: str) -> str | None:
    f = preview_file(model, voice)
    return f"/out/previews/{f.name}?v={int(f.stat().st_mtime)}" if f.is_file() else None


def catalog() -> dict:
    """The voice catalog with each voice's cached preview URL (or None)."""
    cat = schema.voice_catalog(MODELS)
    for mid, entry in cat.items():
        for v in entry["voices"]:
            v["preview"] = preview_url(mid, v["id"])
    return cat


def previews_status() -> dict:
    cat = schema.voice_catalog(MODELS)
    missing = {m: [v["id"] for v in e["voices"] if not preview_file(m, v["id"]).is_file()] for m, e in cat.items()}
    with _preview_lock:
        st = dict(_preview_state)
    return st | {"missing": {m: len(v) for m, v in missing.items()},
                 "total_voices": sum(len(e["voices"]) for e in cat.values())}


def _publish_previews(**extra) -> None:
    hub.publish("previews", previews_status() | extra)


def request_previews(models: list[str] | None = None, voices: list[str] | None = None, force: bool = False) -> dict:
    """Queue preview generation, one job per model so other work can slip in between."""
    cat = schema.voice_catalog(MODELS)
    with _pending_lock:
        waiting = {(j["model"], v) for j in _pending if j["kind"] == "previews" for v in j["voices"]}
    queued = 0
    for mid in PREVIEW_ORDER:
        if models and mid not in models or mid not in cat:
            continue
        ids = [v["id"] for v in cat[mid]["voices"] if voices is None or v["id"] in voices]
        todo = [v for v in ids if (mid, v) not in waiting and (force or not preview_file(mid, v).is_file())]
        if not todo:
            continue
        with _preview_lock:
            if not _preview_state["running"]:
                _preview_state.update(done=0, total=0, errors=[])
            _preview_state["running"] = True
            _preview_state["total"] += len(todo)
        submit("previews", model=mid, voices=todo, force=force, label=f"Previews · {MODELS[mid]['name']}")
        queued += len(todo)
    _publish_previews()
    return {"queued": queued}


def _synthesize(mid: str, voice: str, text: str, lang: str = "en") -> tuple[np.ndarray, int]:
    """Generate one short clip with a model's defaults and the given voice."""
    field = schema.VOICE_FIELD[mid]
    raw: dict = {field: voice}
    if mid == "chatterbox-ml":
        raw["lang"] = lang
    else:
        raw["lang"] = "english"
    params, err = schema.clean(MODELS[mid]["groups"], raw)
    if err:
        raise ValueError(err)
    if mid == "qwen-clone":
        # ponytail: fixed cap (~32 s of audio), derive from text length if previews get longer
        params["max_tokens"] = min(params.get("max_tokens", 2000), 400)
    if "seed" in params:
        params["seed"] = 1234  # previews are reproducible
    _ensure_loaded(mid, params=params)
    parts: list[np.ndarray] = []
    ref_path = str(schema.REFS / params["ref"]) if params.get("ref") else None
    if mid in ("qwen-clone", "ming") and params.get("ref") and not params.get("ref_text"):
        params["ref_text"] = schema.ref_text(params["ref"])
    sr = mlx_engine.generate(mid, mlx_engine.S.model, [text], params, ref_path,
                             lambda i, a, info: parts.append(a), lambda i, seg: None, _cancel.is_set)
    audio = np.concatenate(parts).astype(np.float32) if parts else np.zeros(0, np.float32)
    if len(audio) < sr // 2:
        raise RuntimeError("no speech produced; for a clone, check the voice's .txt transcript matches its clip")
    return audio, sr


def _make_preview(mid: str, voice: str) -> str:
    lang = "en"
    if mid == "chatterbox-ml" and voice:
        lang = schema.ref_lang(voice)  # Hindi voices sample in Hindi, the rest in English
    audio, sr = _synthesize(mid, voice, PREVIEW_TEXT.get(lang, PREVIEW_TEXT["en"]), lang)
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    dest = preview_file(mid, voice)
    raw = dest.with_name(dest.stem + ".raw.wav")
    sf.write(str(raw), audio, sr, subtype="FLOAT")
    try:
        postfx.process(raw, dest.with_suffix(""), PREVIEW_POSTFX)
    finally:
        raw.unlink(missing_ok=True)
    return preview_url(mid, voice)


def _run_previews(job: dict) -> None:
    mid = job["model"]
    try:
        for voice in job["voices"]:
            if _cancel.is_set():
                raise mlx_engine.Cancelled()
            if not job.get("force") and preview_file(mid, voice).is_file():
                with _preview_lock:
                    _preview_state["done"] += 1
                continue  # made by an earlier request while this one waited
            with _preview_lock:
                _preview_state["current"] = {"model": mid, "voice": voice}
            _publish_previews()
            try:
                url = _make_preview(mid, voice)
                added = {"model": mid, "voice": voice, "url": url}
            except mlx_engine.Cancelled:
                raise
            except Exception as exc:  # one bad voice should not stop the rest
                traceback.print_exc()
                added = None
                with _preview_lock:
                    _preview_state["errors"].append(f"{MODELS[mid]['name']} / {voice or 'built-in'}: {exc}")
            with _preview_lock:
                _preview_state["done"] += 1
            _publish_previews(added=added)
    finally:
        with _pending_lock:
            more = any(j["kind"] == "previews" for j in _pending)
        if not more:
            with _preview_lock:
                _preview_state.update(running=False, current=None)
            _publish_previews()


def delete_previews(voice: str) -> None:
    for mid in MODELS:
        preview_file(mid, voice).unlink(missing_ok=True)


# --- processing a saved take ------------------------------------------------------
# Voice (denoise, pro voice), clean-up and level can be applied to any take later, always
# from its raw file. Jobs run on the worker thread, never alongside an MLX model generating.

PROC_DEFAULTS = {"denoise": (1.0, 0.1), "pro": (2.0, 0.1)}  # startup s, s per audio s (M1, CPU)
FINISH_S = 1.5


def _proc_estimate(step: str, audio_s: float) -> float:
    start, per = PROC_DEFAULTS[step]
    return start + _read_json(PROC_STATS, {}).get(step, per) * audio_s


def _learn_proc(timings: dict, audio_s: float) -> None:
    if not timings or audio_s < 3:  # short takes are mostly startup time
        return
    stats = _read_json(PROC_STATS, {})
    for step, took in timings.items():
        if step not in PROC_DEFAULTS:
            continue
        per = max(0.01, (took - PROC_DEFAULTS[step][0]) / audio_s)
        old = stats.get(step)
        stats[step] = round(per if old is None else old * 0.6 + per * 0.4, 3)
    PROC_STATS.write_text(json.dumps(stats, indent=1))


def _raw_seconds(path: Path) -> float:
    try:
        return float(sf.info(str(path)).duration)
    except Exception:
        return 0.0


def _plan(opts: dict, cache: dict, audio_s: float) -> list[tuple[str, float]]:
    """(step, estimated seconds) for one take; cached repairs cost nothing."""
    plan = []
    for key in postfx.repair_keys(opts):
        if cache.get(key) and (OUT / cache[key]).is_file():
            continue
        step = "pro" if key.rsplit("-", 1)[-1].startswith("pro") else "denoise"
        plan.append((step, _proc_estimate(step, audio_s)))
    return plan + [("finish", FINISH_S)]


def _tracker(plan: list[tuple[str, float]], report) -> callable:
    """postfx progress callback -> report(step, fraction of this take done)."""
    total = sum(e for _, e in plan) or 1.0
    names = [n for n, _ in plan]

    def progress(step: str, elapsed: float) -> None:
        name = step if step in names else "finish"
        i = names.index(name)
        before = sum(e for _, e in plan[:i])
        est = plan[i][1]
        report(step, (before + min(0.95, elapsed / est if est else 1) * est) / total)
    return progress


def _postfx_for_new_take(job: dict, raw: Path, stem: Path, cache: dict) -> tuple[dict, dict, str | None]:
    """Process a fresh take. If repair is stopped or fails, keep the take and save it without repair."""
    opts = postfx.resolve(job["postfx"])
    audio_s = _raw_seconds(raw)
    track = _tracker(_plan(opts, cache, audio_s),
                     lambda step, frac: _job_update(job, stage="postfx", step=step, pct=round(94 + 5 * frac, 2)))
    try:
        post = postfx.process(raw, stem, opts, cache, track, _cancel.is_set)
        _learn_proc(post.get("timings"), audio_s)
        return post, opts, None
    except Exception as exc:
        if not (opts.get("denoise") or opts.get("pro")):
            raise
        traceback.print_exc()
        why = "Stopped during noise removal / pro voice" if isinstance(exc, postfx.Cancelled) else f"Noise removal / pro voice failed ({exc})"
        plain = {**opts, "denoise": False, "pro": False}
        post = postfx.process(raw, stem, plain, cache)
        return post, plain, f"{why}; saved without them. Use ⋯ → Process audio to try again."


def reprocess(job_id: str, opts: dict, progress=None, cancelled=None) -> dict:
    rec = find_take(job_id)
    if not rec:
        raise KeyError("No such take")
    raw = OUT / rec["files"]["raw"]
    if not raw.is_file():
        raise FileNotFoundError("The raw take was deleted")
    opts = postfx.resolve(opts)
    old_files = dict(rec["files"])
    cache = {k: v for k, v in old_files.items() if k not in ("raw", "final")}
    stem = OUT / f"{rec['model']}-{rec['id']}"
    post = postfx.process(raw, stem, opts, cache, progress, cancelled)
    files = {**cache, "raw": old_files["raw"], "final": post["file"]}
    updated = update_history(job_id, {"postfx": opts, "post": post, "duration": post["duration"], "files": files})
    if not updated:  # deleted while it was being processed
        for name in set(files.values()) - set(old_files.values()):
            (OUT / name).unlink(missing_ok=True)
        (OUT / post["file"]).unlink(missing_ok=True)
        raise KeyError("The take was deleted")
    old_final = old_files.get("final")
    if old_final and old_final != post["file"]:
        (OUT / old_final).unlink(missing_ok=True)
    _learn_proc(post.get("timings"), _raw_seconds(raw))
    hub.publish("history", {"updated": updated})
    return updated


def _run_process(job: dict) -> None:
    ids, opts = job["ids"], postfx.resolve(job["postfx"])
    n = len(ids)
    errors: list[str] = []
    done: list[str] = []
    _job_update(job, True, status="running", stage="process", started=time.time(), takes=n, take=0, pct=0,
                done_ids=done)
    for i, tid in enumerate(ids):
        if _cancel.is_set():
            raise mlx_engine.Cancelled()
        rec = find_take(tid)
        if not rec:
            continue  # deleted while queued
        cache = {k: v for k, v in (rec.get("files") or {}).items() if k not in ("raw", "final")}
        plan = _plan(opts, cache, _raw_seconds(OUT / rec["files"]["raw"]))
        report = lambda step, frac, i=i, tid=tid: _job_update(
            job, stage="process", step=step, take=i, current_id=tid, pct=round(100 * (i + frac) / n, 2))
        report(plan[0][0], 0)
        try:
            reprocess(tid, opts, _tracker(plan, report), _cancel.is_set)
            done.append(tid)
        except postfx.Cancelled:
            raise mlx_engine.Cancelled()
        except KeyError:
            continue
        except Exception as exc:
            if not find_take(tid):
                continue  # deleted mid-way; its files went with it
            traceback.print_exc()
            errors.append(str(exc) or exc.__class__.__name__)
        _job_update(job, True, take=i + 1, pct=round(100 * (i + 1) / n, 2), done_ids=done)
    if errors and not done:
        raise RuntimeError(errors[0])
    _job_update(job, True, status="done", stage="done", step=None, current_id=None, pct=100,
                note=f"{len(errors)} of {n} failed: {errors[0]}" if errors
                else None if done else "the takes were deleted")


def _worker() -> None:
    global _current
    while True:
        job = _tasks.get()
        with _pending_lock:
            if job.get("cancelled"):
                continue
            _pending[:] = [j for j in _pending if j["id"] != job["id"]]
        _publish_queue()
        _cancel.clear()
        _current = job
        try:
            if job["kind"] == "generate":
                _run_generate(job)
            elif job["kind"] == "load":
                _job_update(job, True, status="running", stage="load", started=time.time())
                _ensure_loaded(job["model"], job)
                _job_update(job, True, status="done", stage="ready", pct=100, load=None)
            elif job["kind"] == "unload":
                _unload(job["model"])
                _job_update(job, True, status="done", stage="unloaded", pct=100)
            elif job["kind"] == "previews":
                _run_previews(job)
            elif job["kind"] == "process":
                _run_process(job)
        except (mlx_engine.Cancelled, postfx.Cancelled):
            _job_update(job, True, status="cancelled", stage="cancelled", load=None)
        except Exception as exc:
            traceback.print_exc()
            if job["kind"] == "previews":
                pass
            else:
                _job_update(job, True, status="error", stage="error", error=str(exc) or exc.__class__.__name__,
                            load=None)
        finally:
            if "done" in job:
                job["done"].set()
            _current = None
            _cancel.clear()
            publish_models(True)


def start() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    _init_models()
    publish_models(True)
    _publish_queue()
    threading.Thread(target=_worker, name="jobs", daemon=True).start()
