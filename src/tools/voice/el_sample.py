"""Render a reference clip for voice cloning with the ElevenLabs API, then add it to the library.

    uv run src/tools/voice/el_sample.py <voice_id> --name mark-el
    make clone VOICE=mark-el MODEL=qwen TEXT="..."

Qwen cloning is in-context: the reference clip IS the style prompt, so this asks for
copy with varied delivery (statements, a question, an exclamation, a number, a pause)
rather than one flat sentence. Because we know exactly what we asked ElevenLabs to say,
the reference transcript is written from that text instead of being guessed by whisper,
which is what Qwen's text/audio alignment wants.

ELEVENLABS_API_KEY comes from .env at the repo root. The voice_id is in the URL of the
voice's page in the ElevenLabs Voice Library.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

import clone  # same directory: ffmpeg(), duration(), add_voice(), MAX_REF_S, SR

API = "https://api.elevenlabs.io/v1/text-to-speech"
MODEL = "eleven_multilingual_v2"
# ~14 s at a casual pace: under clone.MAX_REF_S, so the whole clip is kept and the
# transcript below still matches it word for word.
REF_TEXT = (
    "Okay, so here's the thing nobody tells you about this. "
    "You'd think it takes a huge team, right? It doesn't. "
    "Two people built the whole thing in about nine months, and honestly, it just works. "
    "That's wild!"
)


def key() -> str:
    env = clone.REPO / ".env"
    if env.is_file():
        for line in env.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() == "ELEVENLABS_API_KEY" and v.strip():
                os.environ.setdefault("ELEVENLABS_API_KEY", v.strip())
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        raise SystemExit("no ELEVENLABS_API_KEY in the environment or .env")
    return k


def render(voice_id: str, text: str, stability: float, similarity: float, style: float) -> bytes:
    """Raw PCM, signed 16-bit little-endian, 24 kHz mono - the rate the library wants anyway."""
    body = json.dumps({
        "text": text,
        "model_id": MODEL,
        "voice_settings": {"stability": stability, "similarity_boost": similarity,
                           "style": style, "use_speaker_boost": True},
    }).encode()
    req = urllib.request.Request(
        f"{API}/{voice_id}?output_format=pcm_24000",
        data=body, method="POST",
        headers={"xi-api-key": key(), "Content-Type": "application/json", "Accept": "audio/pcm"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise SystemExit(f"ElevenLabs returned {e.code}: {detail}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voice_id", help="ElevenLabs voice id (from the voice's page URL)")
    ap.add_argument("--name", required=True, help="name to save it under in src/assets/voices/")
    ap.add_argument("--text", default=REF_TEXT, help="what the reference clip should say")
    ap.add_argument("--stability", type=float, default=0.45, help="lower keeps natural variation in the delivery")
    ap.add_argument("--similarity", type=float, default=0.75)
    ap.add_argument("--style", type=float, default=0.0, help="style exaggeration; 0 is the most natural")
    a = ap.parse_args()

    pcm = render(a.voice_id, a.text, a.stability, a.similarity, a.style)
    secs = len(pcm) / 2 / clone.SR
    print(f"[el] {len(pcm) / 1024:.0f} KiB of pcm, {secs:.1f} s", file=sys.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        raw, wav = Path(tmp) / "ref.pcm", Path(tmp) / f"{a.name}.wav"
        raw.write_bytes(pcm)
        clone.ffmpeg("-f", "s16le", "-ar", str(clone.SR), "-ac", "1", "-i", str(raw), str(wav))
        ref_text: str | None = a.text
        if secs > clone.MAX_REF_S:
            print(f"[el] over {clone.MAX_REF_S:.0f} s, so the clip gets cut at a pause and the "
                  f"transcript would no longer match: falling back to whisper", file=sys.stderr)
            ref_text = None
        clone.add_voice(wav, a.name, ref_text)
    print(clone.VOICES / f"{a.name}.wav")


if __name__ == "__main__":
    main()
