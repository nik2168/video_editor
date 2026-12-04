"""Turn a Whisper transcript of the FINAL mix into two-line YouTube captions -> <delivery>/<slug>.en.srt.

  whisper-cli -m ~/.cache/hyperframes/whisper/models/ggml-medium.en.bin -f final16k.wav -t 4 -np -oj -of <iterations>/transcript
  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/captions.py <project> [<iterations>/transcript.json]
Then diff the captions against script.txt (qa.md) and add any mishearing to video.json "caption_fixes".
"""
from __future__ import annotations

import json
import re
import sys
import textwrap
from pathlib import Path

from project import CFG, DELIVERY, ITER, SLUG, timeline as load_timeline

# Fixes for words Whisper gets wrong, applied to each caption line in order: video.json "caption_fixes": [["regex", "text"], ...]
REPLACEMENTS = [(r"\b(\d+)GB\b", r"\1 GB")] + [tuple(p) for p in CFG.get("caption_fixes", [])]


def timecode(ms):
    seconds, millis = divmod(round(ms), 1000)
    minutes, second = divmod(seconds, 60)
    hour, minute = divmod(minutes, 60)
    return f"{hour:02}:{minute:02}:{second:02},{millis:03}"


def cues(transcript, first_spoken_ms, max_len=42):
    for segment in transcript["transcription"]:
        text = segment["text"].strip()
        if not text:
            continue
        for pattern, replacement in REPLACEMENTS:
            text = re.sub(pattern, replacement, text)
        lines = textwrap.wrap(text, width=max_len, break_long_words=False, break_on_hyphens=False)
        parts = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        offsets = segment["offsets"]
        start, end = offsets["from"], offsets["to"]
        if start == 0:
            start = first_spoken_ms
        if end <= start:
            continue
        widths = [sum(map(len, part)) for part in parts]
        remaining = sum(widths)
        left = start
        for width, part in zip(widths, parts):
            right = left + round((end - left) * width / remaining)
            if right > left:
                yield left, right, "\n".join(part)
            remaining -= width
            left = right


if __name__ == "__main__":
    transcript = Path(sys.argv[1]) if len(sys.argv) > 1 else ITER / "transcript.json"
    timeline = load_timeline()
    first_spoken_ms = round(timeline["sections"][0]["lead"] * 1000)
    entries = list(cues(json.loads(transcript.read_text()), first_spoken_ms))
    assert len(entries) >= 50
    assert all(a[1] <= b[0] for a, b in zip(entries, entries[1:]))
    (DELIVERY / f"{SLUG}.en.srt").write_text("".join(
        f"{i}\n{timecode(start)} --> {timecode(end)}\n{text}\n\n"
        for i, (start, end, text) in enumerate(entries, start=1)
    ))
