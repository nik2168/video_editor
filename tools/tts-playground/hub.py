"""Fan-out of server events to every open SSE connection."""

from __future__ import annotations

import json
import queue
import threading
import time

_subs: set[queue.Queue] = set()
_lock = threading.Lock()
_last: dict[str, dict] = {}  # latest event per sticky name, replayed to new subscribers
STICKY = {"system", "models", "job", "queue", "previews"}


def subscribe() -> queue.Queue:
    q: queue.Queue = queue.Queue(maxsize=4000)
    with _lock:
        _subs.add(q)
        for name, data in _last.items():
            q.put_nowait((name, data))
    return q


def unsubscribe(q: queue.Queue) -> None:
    with _lock:
        _subs.discard(q)


def publish(name: str, data: dict) -> None:
    with _lock:
        if name in STICKY:
            _last[name] = data
        dead = []
        for q in _subs:
            try:
                q.put_nowait((name, data))
            except queue.Full:
                dead.append(q)
        for q in dead:
            _subs.discard(q)


def encode(name: str, data: dict) -> bytes:
    return f"event: {name}\ndata: {json.dumps(data, separators=(',', ':'))}\n\n".encode()


class Throttle:
    """Publish at most every `interval` seconds, but always let `force` through."""

    def __init__(self, interval: float = 0.1):
        self.interval = interval
        self._t = 0.0

    def ready(self, force: bool = False) -> bool:
        now = time.monotonic()
        if force or now - self._t >= self.interval:
            self._t = now
            return True
        return False
