"""Ming-3.0-tts worker. It runs in the Ming venv (PyTorch), not the playground's MLX env.

    src/tools/ming-tts/.venv/bin/python ming_worker.py inclusionAI/Ming-3.0-tts-0.5b

Protocol: one JSON object per line. On start it prints {"ready": true, "sr": ...}; then
each request line {"text", "voice", "out", ...} gets one reply line {"ok": true, ...} or
{"error": "..."}. The wav goes to req["out"]. Closing stdin ends the process.
"""

import json
import os
import sys
import time
from pathlib import Path

# Library prints would corrupt the protocol, so keep stdout for replies and point fd 1 at stderr
proto = os.fdopen(os.dup(1), "w", buffering=1)
os.dup2(2, 1)
sys.stdout = sys.stderr

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "src" / "tools" / "ming-tts" / "repo"))

import torch  # noqa: E402

device = "mps" if torch.backends.mps.is_available() else "cpu"
# Ming hard-codes torch.autocast("cuda"); on a Mac that does nothing, f32 meets bf16 weights and MPS asserts
_autocast = torch.autocast
torch.autocast = lambda device_type, *a, **k: _autocast(device if device_type == "cuda" else device_type, *a, **k)

from ming_tts import MingTTS  # noqa: E402


def send(msg: dict) -> None:
    proto.write(json.dumps(msg) + "\n")


t0 = time.time()
tts = MingTTS(sys.argv[1], device=device, text_normalization=False)


def gpu_bytes() -> int:
    return torch.mps.driver_allocated_memory() if device == "mps" else 0


send({"ready": True, "sr": tts.sample_rate, "device": device, "load_s": round(time.time() - t0, 2), "mem": gpu_bytes()})

for line in sys.stdin:
    req = json.loads(line)
    try:
        if req.get("seed") is not None:
            torch.manual_seed(int(req["seed"]))
        voice = req.get("voice") or ""
        if voice.startswith("ip:"):
            kw = dict(task="IP", controls={"ip": voice[3:]}, use_zero_spk_emb=True)
        elif voice:
            kw = dict(task="TTS", language_id=req["lang"], prompt_wav_path=voice,
                      prompt_text=req.get("ref_text") or None, use_spk_emb=True)
        else:
            kw = dict(task="VOICE_DESIGN", controls={"style": req["style"]}, use_zero_spk_emb=True)
        t = time.time()
        wav = tts.synthesize(text=req["text"], output_path=req["out"], cfg=req["cfg"], sigma=req["sigma"],
                             temperature=req["temperature"], **kw)
        if device == "mps":
            torch.mps.synchronize()
        mem = gpu_bytes()
        send({"ok": True, "proc_s": round(time.time() - t, 3), "samples": int(wav.shape[-1]), "mem": mem, "peak_gb": round(mem / 1e9, 3)})
    except Exception as exc:  # report it and stay up for the next request
        send({"error": f"{type(exc).__name__}: {exc}"})
