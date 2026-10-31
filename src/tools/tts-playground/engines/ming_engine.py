"""Ming-3.0-tts in the playground: a PyTorch worker process driven over stdin/stdout.

Ming needs torch/transformers versions that clash with mlx-audio, so it lives in its own venv
(src/tools/ming-tts, `make ming-setup`). mlx_engine hands every "ming" call here. Unloading kills
the worker, which frees all of its memory, so the one-model-in-RAM rule still holds.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

import numpy as np

REPO = Path(__file__).resolve().parents[4]
PY = REPO / "src" / "tools" / "ming-tts" / ".venv" / "bin" / "python"
WORKER = Path(__file__).with_name("ming_worker.py")


class Worker:
    def __init__(self, repo: str):
        if not PY.is_file() or not (REPO / "src" / "tools" / "ming-tts" / "repo").is_dir():
            raise RuntimeError("Ming is not set up. Run `make ming-setup` once.")
        env = {**os.environ, "HF_HUB_OFFLINE": "1", "PYTORCH_ENABLE_MPS_FALLBACK": "1", "TOKENIZERS_PARALLELISM": "false"}
        # stderr is inherited, so Ming's logs land in the playground's terminal
        self.proc = subprocess.Popen([str(PY), str(WORKER), repo], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     text=True, env=env)
        hello = self._read()
        self.sr = int(hello["sr"])
        self.mem = int(hello.get("mem") or 0)

    def _read(self) -> dict:
        line = self.proc.stdout.readline()
        if not line:
            code = self.proc.wait(5)
            raise RuntimeError(f"Ming worker exited (code {code}); see the playground terminal for its log.")
        return json.loads(line)

    def ask(self, req: dict) -> dict:
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        reply = self._read()
        if "error" in reply:
            raise RuntimeError(f"Ming: {reply['error']}")
        self.mem = int(reply.get("mem") or self.mem)
        return reply

    def rss(self) -> int:
        """Bytes the worker holds: its MPS (GPU) memory, which plain RSS does not count."""
        return self.mem

    def close(self) -> None:
        try:
            self.proc.stdin.close()
            self.proc.wait(5)
        except Exception:
            self.proc.kill()


def generate(w: Worker, segments: list[str], p: dict, ref_path: str | None,
             on_chunk: Callable[[int, np.ndarray, dict], None], on_segment: Callable[[int, str], None],
             cancelled: Callable[[], bool], cancelled_exc: type[Exception]) -> int:
    import soundfile as sf

    # The voice picker puts a clip name or a built-in "ip:<name>" in `ref`; empty + a description = voice design
    ref = p.get("ref") or ""
    voice = ref if ref.startswith("ip:") else (ref_path or "") if ref else ""
    if not voice and not p.get("style"):
        voice = "ip:US_Emma"
    gap = np.zeros(int(w.sr * p.get("segment_gap", 0) / 1000), dtype=np.float32)
    for si, seg in enumerate(segments):
        if cancelled():
            raise cancelled_exc()
        on_segment(si, seg)
        # ponytail: a segment can't be cancelled midway; kill the worker if long segments need that
        fd, out = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        try:
            r = w.ask({"text": seg, "voice": voice, "out": out, "lang": p["lang"], "ref_text": p.get("ref_text") or "",
                       "style": p.get("style") or "", "seed": p.get("seed"), "cfg": p["cfg"], "sigma": p["sigma"],
                       "temperature": p["temperature"]})
            audio, _ = sf.read(out, dtype="float32", always_2d=True)
        finally:
            os.unlink(out)
        audio = audio.mean(axis=1)
        on_chunk(si, audio, {"proc_s": r["proc_s"], "peak_gb": r["peak_gb"], "final": True,
                             "rtf": r["proc_s"] / max(len(audio) / w.sr, 1e-6)})
        if len(gap) and si < len(segments) - 1:
            on_chunk(si, gap, {"silence": True})
    return w.sr
