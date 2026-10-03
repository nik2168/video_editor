"""Persistent Kokoro worker. Runs in the project uv env (.venv), talks JSON lines.

stdin  {"cmd": "load", "model": ..., "voices": ..., "provider": ..., "warmup": true}
       {"cmd": "generate", "id": ..., "text": ..., "voice": ..., ...}
       {"cmd": "cancel"} | {"cmd": "unload"} | {"cmd": "quit"}
stdout {"ev": "progress", "stage": ..., "pct": ..., ...}
       {"ev": "ready", ...} | {"ev": "plan", ...} | {"ev": "chunk", ...}
       {"ev": "done", ...} | {"ev": "error", "message": ...}

A reader thread drains stdin so a cancel lands while a batch is running.
"""

from __future__ import annotations

import base64
import json
import os
import queue
import re
import sys
import threading
import time
import traceback

import numpy as np

_out_lock = threading.Lock()
_cancel = threading.Event()
_commands: queue.Queue = queue.Queue()
_kokoro = None


def emit(ev: str, **fields) -> None:
    line = json.dumps({"ev": ev, **fields}, separators=(",", ":"))
    with _out_lock:
        sys.stdout.write(line + "\n")
        sys.stdout.flush()


def _reader() -> None:
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("cmd") == "cancel":
            _cancel.set()
        else:
            _commands.put(msg)
    _commands.put({"cmd": "quit"})


def _ticker(stage: str, lo: float, hi: float, expected: float | None, stop: threading.Event) -> None:
    start = time.time()
    while not stop.wait(0.12):
        el = time.time() - start
        frac = min(0.95, el / expected) if expected else min(0.9, el / (el + 1.5))
        emit("progress", stage=stage, pct=lo + (hi - lo) * frac, elapsed=el, expected=expected,
             eta=max(0.0, expected - el) if expected else None)


def _timed(stage: str, lo: float, hi: float, expected: float | None, fn):
    stop = threading.Event()
    t = threading.Thread(target=_ticker, args=(stage, lo, hi, expected, stop), daemon=True)
    t.start()
    start = time.time()
    try:
        return fn(), time.time() - start
    finally:
        stop.set()
        t.join(1)


def load(msg: dict) -> None:
    global _kokoro
    t0 = time.time()
    exp = msg.get("expected") or {}
    model_path, voices_path = msg["model"], msg["voices"]
    os.environ["ONNX_PROVIDER"] = msg.get("provider") or "CPUExecutionProvider"

    # Read the weights once so the bar follows real disk reads; the session then
    # builds from the page cache
    total = os.path.getsize(model_path) + os.path.getsize(voices_path)
    done = 0
    last = 0.0
    for path in (model_path, voices_path):
        with open(path, "rb") as fh:
            while True:
                block = fh.read(8 * 1024 * 1024)
                if not block:
                    break
                done += len(block)
                now = time.time()
                if now - last > 0.05:
                    last = now
                    el = now - t0
                    rate = done / el if el > 0 else 0
                    emit("progress", stage="weights", pct=2 + 48 * done / total, bytes=done, total=total,
                         rate=rate, eta=(total - done) / rate if rate else None, file=os.path.basename(path))
    read_s = time.time() - t0
    emit("progress", stage="weights", pct=50, bytes=total, total=total)

    def build():
        from kokoro_onnx import Kokoro

        return Kokoro(model_path, voices_path)

    _kokoro, session_s = _timed("session", 50, 92, exp.get("session_s"), build)

    warm_s = 0.0
    if msg.get("warmup", True):
        _, warm_s = _timed("warmup", 92, 99.5, exp.get("warm_s"),
                           lambda: _kokoro.create("Hi.", voice="af_heart", lang="en-us"))
    emit("ready", load_s=time.time() - t0, read_s=read_s, session_s=session_s, warm_s=warm_s,
         bytes=total, providers=_kokoro.sess.get_providers(), has_timings=bool(_kokoro.has_timings),
         voices=_kokoro.get_voices())


def _words(spoken) -> list[list[float]]:
    """Group phoneme timings into words at the spaces."""
    words: list[list[float]] = []
    cur = None
    for t in spoken:
        if t.phoneme == " ":
            if cur:
                words.append(cur)
            cur = None
            continue
        if cur is None:
            cur = [t.start, t.end]
        else:
            cur[1] = t.end
    if cur:
        words.append(cur)
    return [[round(a, 3), round(b, 3)] for a, b in words]


def _send_chunk(job: str, index: int, audio: np.ndarray, sr: int, spoken, t0: float, phonemes: str) -> None:
    emit("chunk", id=job, i=index, sr=sr, n=int(len(audio)), t=time.time() - t0,
         pcm=base64.b64encode(np.asarray(audio, dtype=np.float32).tobytes()).decode(),
         words=_words(spoken), phonemes=phonemes)


def _split_sentences(batches, sp: float, cp: float):
    """Break Kokoro's phoneme batches at sentence ends so audio streams sooner."""
    from kokoro_onnx.chunker import pause_after

    out = []
    for batch, pause in batches:
        parts = [x for x in re.split(r"(?<=[.!?])\s+", batch) if x.strip()]
        for j, part in enumerate(parts):
            out.append((part, pause if j == len(parts) - 1 else pause_after(part, sp, cp)))
    return out


def generate(msg: dict) -> None:
    from kokoro_onnx.config import SAMPLE_RATE
    from kokoro_onnx.pauses import insert as insert_pauses
    from kokoro_onnx.sliding import timings

    if _kokoro is None:
        raise RuntimeError("Kokoro is not loaded")
    k = _kokoro
    job = msg["id"]
    t0 = time.time()
    voice = k.get_voice_style(msg["voice"])
    if msg.get("voice_b"):
        b = float(msg.get("blend", 0.0))
        voice = (1 - b) * voice + b * k.get_voice_style(msg["voice_b"])
    speed = float(msg.get("speed", 1.0))
    sp, cp = float(msg.get("sentence_pause", 0.25)), float(msg.get("clause_pause", 0.1))
    trim = bool(msg.get("trim", True))
    voice, phonemes, batches = k._prepare(msg["text"], voice, speed, msg.get("lang", "en-us"),
                                          bool(msg.get("is_phonemes")), sp, cp)
    if msg.get("stream_by", "sentence") == "sentence":
        batches = _split_sentences(batches, sp, cp)
    # Which text word each phoneme word belongs to, so timings can light up the
    # words the reader typed (a number like 2026 becomes several phoneme words)
    word_map = None
    if not msg.get("is_phonemes"):
        word_map = []
        for i, m in enumerate(re.finditer(r"\S+", msg["text"])):
            try:
                n = len(k.tokenizer.phonemize(m.group(0), msg.get("lang", "en-us")).split())
            except Exception:
                n = 1
            word_map += [i] * n
    emit("plan", id=job, batches=1 if msg.get("continuous") else len(batches), phonemes=phonemes,
         word_map=word_map, t=time.time() - t0)

    if msg.get("continuous"):
        audio, spoken = k._create_continuous(phonemes, voice, speed)
        audio, spoken = insert_pauses(audio, spoken, SAMPLE_RATE, sp, cp)
        _send_chunk(job, 0, audio, SAMPLE_RATE, spoken, t0, phonemes)
    else:
        for i, (ph, pause) in enumerate(batches):
            if _cancel.is_set():
                emit("cancelled", id=job)
                return
            audio, edges = k._create_batch(ph, voice, speed, trim, pause)
            spoken = timings(k.tokenizer.known(ph), edges, SAMPLE_RATE) if edges is not None else []
            audio, spoken = insert_pauses(audio, spoken, SAMPLE_RATE, sp, cp)
            _send_chunk(job, i, audio, SAMPLE_RATE, spoken, t0, ph)
    emit("done", id=job, t=time.time() - t0)


def main() -> None:
    global _kokoro
    threading.Thread(target=_reader, daemon=True).start()
    emit("hello", pid=os.getpid())
    while True:
        msg = _commands.get()
        cmd = msg.get("cmd")
        if cmd == "quit":
            return
        _cancel.clear()
        try:
            if cmd == "load":
                load(msg)
            elif cmd == "generate":
                generate(msg)
            elif cmd == "unload":
                _kokoro = None
                emit("unloaded")
        except Exception as exc:  # report and keep serving
            traceback.print_exc(file=sys.stderr)
            emit("error", id=msg.get("id"), message=str(exc) or exc.__class__.__name__)


if __name__ == "__main__":
    main()
