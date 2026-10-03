"""Qwen3-TTS and Chatterbox Turbo on MLX: measured loading and streamed generation.

Loading progress is real bytes: while a model loads, `mx.load` is wrapped so every
safetensors file it opens is evaluated in ~64 MB batches, and each batch reports
how many bytes are now resident. The short steps around that (building the graph,
the post-load hook, warm-up) are timed against the previous load of that model.
"""

from __future__ import annotations

import gc
import json
import os
import time
from pathlib import Path
from typing import Callable

import numpy as np

STATS = Path(__file__).resolve().parents[1] / "out" / ".load_stats.json"
BATCH_BYTES = 64 * 1024 * 1024
HF_CACHE = Path(os.environ.get("HF_HUB_CACHE") or Path.home() / ".cache" / "huggingface" / "hub")

# Bands of the overall bar
INIT_END, WEIGHTS_END, FINAL_END = 4.0, 90.0, 96.0

Report = Callable[[str, float, dict], None]


class Cancelled(Exception):
    pass


def _stats() -> dict:
    try:
        return json.loads(STATS.read_text())
    except Exception:
        return {}


def _save_stats(key: str, entry: dict) -> None:
    data = _stats()
    data[key] = entry
    STATS.parent.mkdir(parents=True, exist_ok=True)
    STATS.write_text(json.dumps(data, indent=1))


def last_load(key: str) -> dict | None:
    return _stats().get(key)


def repo_dir(repo: str) -> Path:
    return HF_CACHE / ("models--" + repo.replace("/", "--"))


def repo_bytes(repo: str) -> int | None:
    snaps = repo_dir(repo) / "snapshots"
    if not snaps.is_dir():
        return None
    total = 0
    for snap in snaps.iterdir():
        for f in snap.rglob("*.safetensors"):
            try:
                total += f.stat().st_size
            except OSError:
                pass
        break
    return total or None


def cached(repos: list[str]) -> bool:
    return all(repo_bytes(r) for r in repos)


class _State:
    key: str | None = None
    model = None
    default_conds = None  # Chatterbox's built-in voice, restored after cloning
    ref_conds: dict = {}


S = _State()


def loaded_key() -> str | None:
    return S.key


def active_bytes() -> int:
    try:
        import mlx.core as mx

        return mx.get_active_memory()
    except Exception:
        return 0


def unload(report: Report | None = None) -> int:
    if S.model is None:
        return 0
    before = active_bytes()
    if report:
        report("unloading", 0, {"freeing": before})
    S.model = None
    S.key = None
    S.default_conds = None
    S.ref_conds = {}
    gc.collect()
    try:
        import mlx.core as mx

        mx.clear_cache()
    except Exception:
        pass
    return max(0, before - active_bytes())


class _ByteTracker:
    """Wraps mx.load for the duration of a load and reports resident bytes."""

    def __init__(self, total: int, report: Report, t0: float):
        self.total = max(total, 1)
        self.done = 0
        self.report = report
        self.t0 = t0
        self.first_byte_at: float | None = None
        self.last_byte_at: float | None = None
        self.files: list[str] = []

    def __enter__(self):
        import mlx.core as mx

        self._mx = mx
        self._orig = mx.load
        mx.load = self._load
        return self

    def __exit__(self, *exc):
        self._mx.load = self._orig

    def _load(self, path, *args, **kwargs):
        result = self._orig(path, *args, **kwargs)
        weights = result[0] if isinstance(result, tuple) else result
        if not isinstance(weights, dict):
            return result
        self.files.append(Path(str(path)).name)
        if self.first_byte_at is None:
            self.first_byte_at = time.time()
        batch, size = [], 0
        for arr in weights.values():
            batch.append(arr)
            size += arr.nbytes
            if size >= BATCH_BYTES:
                self._eval(batch, size)
                batch, size = [], 0
        if batch:
            self._eval(batch, size)
        self.last_byte_at = time.time()
        return result

    def _eval(self, batch, size):
        self._mx.eval(*batch)
        self.done += size
        frac = min(1.0, self.done / self.total)
        elapsed = time.time() - (self.first_byte_at or self.t0)
        rate = self.done / elapsed if elapsed > 0 else 0
        self.report("weights", INIT_END + (WEIGHTS_END - INIT_END) * frac, {
            "bytes": self.done, "total": self.total, "rate": rate,
            "eta": (self.total - self.done) / rate if rate > 0 else None,
            "file": self.files[-1] if self.files else "",
        })


class _Ticker:
    """Moves the bar through the parts of a load that are not byte reads.

    Before the first weight file: graph construction, timed against the last
    load's `pre_s`. Once every expected byte is resident: sanitize, weight
    assignment and the post-load hook, timed against `post_s`.
    """

    def __init__(self, tracker: "_ByteTracker", report: Report, prev: dict, t0: float):
        import threading

        self.tracker, self.report, self.prev, self.t0 = tracker, report, prev, t0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(1)

    def _run(self) -> None:
        while not self._stop.wait(0.12):
            tr, now = self.tracker, time.time()
            if tr.first_byte_at is None:
                exp = self.prev.get("pre_s")
                el = now - self.t0
                frac = min(0.95, el / exp) if exp else min(0.9, el / (el + 2))
                self.report("init", 1.5 + (INIT_END - 1.5) * frac,
                            {"elapsed": el, "expected": exp, "eta": None})
            elif tr.done >= tr.total * 0.995 and tr.last_byte_at:
                exp = self.prev.get("post_s")
                el = now - tr.last_byte_at
                frac = min(0.95, el / exp) if exp else min(0.9, el / (el + 2))
                self.report("finalize", WEIGHTS_END + (FINAL_END - WEIGHTS_END) * frac,
                            {"elapsed": el, "expected": exp, "eta": max(0.0, exp - el) if exp else None})


def _timed(report: Report, stage: str, lo: float, hi: float, expected: float | None, fn):
    """Run fn on this thread while a helper moves the bar from lo to hi."""
    import threading

    stop = threading.Event()
    start = time.time()
    exp = expected if expected and expected > 0.05 else None

    def tick():
        while not stop.wait(0.12):
            el = time.time() - start
            frac = min(0.95, el / exp) if exp else min(0.9, el / (el + 2))
            report(stage, lo + (hi - lo) * frac,
                   {"elapsed": el, "expected": exp, "eta": max(0.0, exp - el) if exp else None})

    helper = threading.Thread(target=tick, daemon=True)
    helper.start()
    try:
        value = fn()
    finally:
        stop.set()
        helper.join(1)
    return value, time.time() - start


def load(key: str, repos: list[str], report: Report, warmup: bool = True):
    if S.key == key and S.model is not None:
        report("ready", 100, {"cached": True})
        return S.model
    freed = unload(report) if S.model is not None else 0
    if freed:
        report("unloading", 0, {"freed": freed})

    prev = last_load(key) or {}
    total = sum(repo_bytes(r) or 0 for r in repos) or prev.get("bytes") or 1
    t0 = time.time()
    report("init", 0.5, {"total": total})

    if not cached(repos):
        raise RuntimeError(
            f"{repos[0]} is not in the Hugging Face cache. Download it once with "
            f"`hf download {repos[0]}` (the playground runs offline)."
        )

    from mlx_audio.tts.utils import load_model

    report("init", 1.5, {"total": total})
    with _ByteTracker(total, report, t0) as tracker:
        ticker = _Ticker(tracker, report, prev, t0)
        try:
            model = load_model(repos[0])
        finally:
            ticker.stop()
    loaded_at = time.time()
    weights_s = (tracker.last_byte_at or loaded_at) - (tracker.first_byte_at or t0)
    pre_s = (tracker.first_byte_at or t0) - t0
    post_s = loaded_at - (tracker.last_byte_at or loaded_at)
    report("finalize", FINAL_END, {"bytes": tracker.done, "total": total})

    if key == "chatterbox":
        S.default_conds = getattr(model, "_conds", None)
    S.model, S.key = model, key

    warm_s = 0.0
    if warmup:
        def do_warm():
            _warm(key, model)

        _, warm_s = _timed(report, "warmup", FINAL_END, 99.5, prev.get("warm_s"), do_warm)
        if key == "chatterbox" and S.default_conds is not None:
            model._conds = S.default_conds

    total_s = time.time() - t0
    _save_stats(key, {"bytes": tracker.done or total, "pre_s": round(pre_s, 2), "weights_s": round(weights_s, 2),
                      "post_s": round(post_s, 2), "warm_s": round(warm_s, 2), "total_s": round(total_s, 2),
                      "files": tracker.files, "at": time.time()})
    report("ready", 100, {"load_s": total_s, "bytes": tracker.done, "active": active_bytes()})
    return model


def _warm(key: str, model) -> None:
    if key == "qwen-clone":
        return  # the Base model has no voice of its own; it needs a reference
    if key == "qwen":
        for _ in model.generate(text="Hi.", voice="ryan", lang_code="english", max_tokens=8):
            pass
    else:
        for _ in model.generate(text="Hi.", max_tokens=12, split_pattern=None):
            pass


def _prepare_ref(model, ref_path: str | None, norm_loudness: bool) -> None:
    if not ref_path:
        if S.default_conds is not None:
            model._conds = S.default_conds
        return
    cache_key = (ref_path, os.path.getmtime(ref_path), norm_loudness)
    conds = S.ref_conds.get(cache_key)
    if conds is None:
        model.prepare_conditionals(ref_path, norm_loudness=norm_loudness)
        conds = S.ref_conds[cache_key] = model._conds
    model._conds = conds


def generate(
    key: str,
    model,
    segments: list[str],
    p: dict,
    ref_path: str | None,
    on_chunk: Callable[[int, np.ndarray, dict], None],
    on_segment: Callable[[int, str], None],
    cancelled: Callable[[], bool],
) -> int:
    """Stream every segment through the model. Returns the sample rate."""
    import mlx.core as mx

    sr = int(getattr(model, "sample_rate", 24000))
    if p.get("seed") is not None:
        mx.random.seed(int(p["seed"]))
        np.random.seed(int(p["seed"]) % (2**32))
    mx.reset_peak_memory()
    if key == "chatterbox":
        _prepare_ref(model, ref_path, p.get("norm_loudness", True))

    gap = np.zeros(int(sr * p.get("segment_gap", 0) / 1000), dtype=np.float32)
    for si, seg in enumerate(segments):
        if cancelled():
            raise Cancelled()
        on_segment(si, seg)
        if key == "qwen-clone":
            gen = model.generate(
                text=seg, ref_audio=ref_path, ref_text=p.get("ref_text") or None, lang_code=p["lang"],
                temperature=p["temperature"], top_k=p["top_k"], top_p=p["top_p"],
                repetition_penalty=p["repetition_penalty"], max_tokens=p["max_tokens"],
                stream=True, streaming_interval=p["stream_interval"],
            )
        elif key == "qwen":
            gen = model.generate(
                text=seg, voice=p["voice"], instruct=p.get("instruct") or None, lang_code=p["lang"],
                temperature=p["temperature"], top_k=p["top_k"], top_p=p["top_p"],
                repetition_penalty=p["repetition_penalty"], max_tokens=p["max_tokens"],
                stream=True, streaming_interval=p["stream_interval"],
            )
        else:
            gen = model.generate(
                text=seg, temperature=p["temperature"], top_k=p["top_k"], top_p=p["top_p"],
                repetition_penalty=p["repetition_penalty"], max_tokens=p["max_tokens"],
                norm_loudness=p["norm_loudness"], split_pattern=None,
                stream=True, streaming_interval=p["stream_interval"],
            )
        try:
            for res in gen:
                if cancelled():
                    raise Cancelled()
                audio = np.asarray(res.audio, dtype=np.float32).reshape(-1)
                prompt = res.prompt if isinstance(res.prompt, dict) else {}
                on_chunk(si, audio, {
                    "tokens": int(res.token_count or 0),
                    "tok_s": float(prompt.get("tokens-per-sec") or 0),
                    "rtf": float(res.real_time_factor or 0),
                    "proc_s": float(res.processing_time_seconds or 0),
                    "peak_gb": float(res.peak_memory_usage or 0),
                    "final": bool(res.is_final_chunk),
                })
        finally:
            gen.close()
        if len(gap) and si < len(segments) - 1:
            on_chunk(si, gap, {"silence": True})
    if key == "chatterbox" and S.default_conds is not None:
        model._conds = S.default_conds
    return sr
