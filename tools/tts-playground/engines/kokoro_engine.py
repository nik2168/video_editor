"""Server side of the persistent Kokoro worker (see kokoro_worker.py)."""

from __future__ import annotations

import base64
import json
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Callable

import numpy as np

import sysmon

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
PY = REPO / ".venv" / "bin" / "python"  # project uv env
MODEL = REPO / "tools" / "kokoro" / "kokoro-v1.0.onnx"
VOICES = REPO / "tools" / "kokoro" / "voices-v1.0.bin"
WORKER = Path(__file__).resolve().parent / "kokoro_worker.py"
STATS = ROOT / "out" / ".load_stats.json"

Report = Callable[[str, float, dict], None]


class Cancelled(Exception):
    pass


class _Worker:
    def __init__(self, provider: str):
        if not PY.is_file():
            raise FileNotFoundError(f"Kokoro Python not found at {PY}")
        if not MODEL.is_file() or not VOICES.is_file():
            raise FileNotFoundError("Kokoro weights are missing from tools/kokoro/")
        self.provider = provider
        self.proc = subprocess.Popen(
            [str(PY), "-u", str(WORKER)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
        )
        self.events: queue.Queue = queue.Queue()
        self.ready = False
        self.info: dict = {}
        threading.Thread(target=self._read, daemon=True).start()
        threading.Thread(target=self._drain_err, daemon=True).start()
        sysmon.track_pid("kokoro", self.proc.pid)

    def _read(self) -> None:
        assert self.proc.stdout
        for line in self.proc.stdout:
            try:
                self.events.put(json.loads(line))
            except json.JSONDecodeError:
                sys.stderr.write(f"kokoro: {line}")
        self.events.put({"ev": "exit", "code": self.proc.poll()})

    def _drain_err(self) -> None:
        assert self.proc.stderr
        for line in self.proc.stderr:
            sys.stderr.write(f"kokoro: {line}")

    def send(self, msg: dict) -> None:
        assert self.proc.stdin
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def alive(self) -> bool:
        return self.proc.poll() is None

    def stop(self) -> None:
        sysmon.track_pid("kokoro", None)
        try:
            self.send({"cmd": "quit"})
            self.proc.wait(3)
        except Exception:
            self.proc.kill()


_w: _Worker | None = None
_lock = threading.Lock()


def loaded() -> bool:
    return _w is not None and _w.ready and _w.alive()


def info() -> dict:
    return dict(_w.info) if _w else {}


def pid() -> int | None:
    return _w.proc.pid if _w and _w.alive() else None


def _stats() -> dict:
    try:
        return json.loads(STATS.read_text()).get("kokoro", {})
    except Exception:
        return {}


def _save_stats(entry: dict) -> None:
    try:
        data = json.loads(STATS.read_text())
    except Exception:
        data = {}
    data["kokoro"] = entry
    STATS.parent.mkdir(parents=True, exist_ok=True)
    STATS.write_text(json.dumps(data, indent=1))


def last_load() -> dict | None:
    return _stats() or None


def disk_bytes() -> int:
    return sum(p.stat().st_size for p in (MODEL, VOICES) if p.is_file())


def unload() -> None:
    global _w
    with _lock:
        if _w:
            _w.stop()
        _w = None


def load(provider: str, report: Report, warmup: bool = True) -> None:
    global _w
    with _lock:
        if _w and _w.ready and _w.alive() and _w.provider == provider:
            report("ready", 100, {"cached": True})
            return
        if _w:
            _w.stop()
        report("spawn", 0.5, {})
        _w = _Worker(provider)
        w = _w
    hello = w.events.get(timeout=30)
    if hello.get("ev") != "hello":
        raise RuntimeError(f"Kokoro worker failed to start: {hello}")
    report("spawn", 2, {"pid": hello.get("pid")})
    w.send({"cmd": "load", "model": str(MODEL), "voices": str(VOICES), "provider": provider,
            "warmup": warmup, "expected": _stats()})
    while True:
        ev = w.events.get(timeout=300)
        kind = ev.get("ev")
        if kind == "progress":
            report(ev.pop("stage"), ev.pop("pct"), ev)
        elif kind == "ready":
            w.ready = True
            w.info = {k: ev[k] for k in ("providers", "has_timings", "voices") if k in ev}
            _save_stats({k: round(ev[k], 2) for k in ("load_s", "read_s", "session_s", "warm_s") if k in ev}
                        | {"bytes": ev.get("bytes"), "total_s": round(ev.get("load_s", 0), 2), "at": time.time()})
            report("ready", 100, {"load_s": ev.get("load_s"), "bytes": ev.get("bytes")})
            return
        elif kind in {"error", "exit"}:
            unload()
            raise RuntimeError(ev.get("message") or f"Kokoro worker exited ({ev.get('code')})")


def cancel() -> None:
    if _w and _w.alive():
        _w.send({"cmd": "cancel"})


def generate(
    job_id: str,
    text: str,
    p: dict,
    on_plan: Callable[[int, str, list[int] | None], None],
    on_chunk: Callable[[int, np.ndarray, dict], None],
    cancelled: Callable[[], bool],
) -> int:
    w = _w
    if not w or not w.alive():
        raise RuntimeError("Kokoro is not loaded")
    # Drop anything left over from an earlier cancelled job
    while not w.events.empty():
        w.events.get_nowait()
    w.send({"cmd": "generate", "id": job_id, "text": text, **{k: v for k, v in p.items() if k != "provider"}})
    sent_cancel = False
    sr = 24000
    while True:
        if cancelled() and not sent_cancel:
            cancel()
            sent_cancel = True
        try:
            ev = w.events.get(timeout=0.2)
        except queue.Empty:
            if not w.alive():
                raise RuntimeError("Kokoro worker exited during generation")
            continue
        kind = ev.get("ev")
        if ev.get("id") not in (None, job_id):
            continue
        if kind == "plan":
            on_plan(int(ev["batches"]), ev.get("phonemes", ""), ev.get("word_map"))
        elif kind == "chunk":
            if sent_cancel:
                continue
            sr = int(ev["sr"])
            audio = np.frombuffer(base64.b64decode(ev["pcm"]), dtype=np.float32)
            on_chunk(int(ev["i"]), audio, {"words": ev.get("words") or [], "t": ev.get("t"),
                                           "phonemes": ev.get("phonemes", "")})
        elif kind == "done":
            if sent_cancel:
                raise Cancelled()
            return sr
        elif kind == "cancelled":
            raise Cancelled()
        elif kind == "error":
            raise RuntimeError(ev.get("message") or "Kokoro failed")
        elif kind == "exit":
            raise RuntimeError("Kokoro worker exited during generation")
