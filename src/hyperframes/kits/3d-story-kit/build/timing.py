"""Resolve every shot's start, length and beat times from the narration takes -> build/timeline.json.

  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/timing.py <project>
A shot starts on the first word of its anchor phrase (which must occur exactly once in its section).
Quote clips (`# CLIP name` in the script) are inserted at their holes. Fails loudly on a repeated visual,
a shot under 0.45 s, or a clip cut short.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

import soundfile as sf

from project import FPS, LEAD, LEADS, PROJECT, SHOTS, TAIL, TAILS, VOICE_DIR, VOICE_RATE
import voice

FOOTAGE_RANGES = ("cam", "stock", "apple", "event")  # may reuse a source file, never the same source seconds


def on_frame(seconds):
    return round(seconds * FPS) / FPS


def read_groups(section, text):
    """Return normalized words and offsets for each cached take used in the master."""
    time = 0.06
    tokens, clips = [], []
    for kind, line in voice.plan(text):
        if kind == "gap":
            time += float(line)
            continue
        if kind == "clip":
            clips.append((line, time + voice.CLIP_PRE))
            time += voice.CLIP_PRE + voice.clip_len(line) + voice.CLIP_POST
            continue
        key = hashlib.sha1(line.encode()).hexdigest()[:10]
        length = sf.info(voice.PARTS / f"{section}-{key}.wav").duration
        group_words = re.findall(r"[\w]+(?:[’'][\w]+)*", line.lower())
        group_time = sum(max(2.5, len(word)) for word in group_words)
        cursor = time
        for word in group_words:
            tokens.append((word, cursor))
            cursor += length * max(2.5, len(word)) / group_time
        time += length
    return clips, tokens


def lookup(phrase, tokens):
    words = re.findall(r"[\w]+(?:[’'][\w]+)*", voice.say(phrase).lower().replace("'", "’"))
    stream = [word.replace("'", "’") for word, _ in tokens]
    hits = [i for i in range(len(stream) - len(words) + 1) if stream[i:i + len(words)] == words]
    if len(hits) != 1:
        raise ValueError(f"Expected a unique narration anchor for {phrase!r}, found {len(hits)}")
    return tokens[hits[0]][1]


def identity(spec):
    k = spec["kind"]
    for key in ("mode", "file", "text", "src"):
        if key in spec:
            return (k, spec[key])
    return ("card", k)


def require_unique_visuals(sections):
    """No asset, 3D mode, card or footage range twice. Footage may be reused only for disjoint source seconds."""
    used = {}
    for section in sections:
        for shot in section["shots"]:
            spec, key = shot["spec"], identity(shot["spec"])
            span = (spec.get("in", 0), spec.get("in", 0) + shot["duration"])
            for other_span, where in used.get(key, []):
                if key[0] in FOOTAGE_RANGES and (span[1] <= other_span[0] or span[0] >= other_span[1]):
                    continue
                raise ValueError(f"Visual {key} in {section['id']} repeats {where} (source {span} vs {other_span})")
            used.setdefault(key, []).append((span, f"{section['id']}@{shot['start']}"))


def prepare():
    script = voice.sections()
    lengths = {key: sf.info(VOICE_DIR / f"{key}.wav").duration for key in script}
    lead = {key: LEADS.get(key, LEAD) for key in script}
    tail = {key: TAILS.get(key, TAIL) for key in script}
    rate = VOICE_RATE
    sections, playhead = [], 0
    for section, words in script.items():
        duration = on_frame(lead[section] + lengths[section] / rate + tail[section])
        clips, tokens = read_groups(section, words)
        at = lambda a: a if isinstance(a, (int, float)) else lead[section] + lookup(a, tokens) / rate
        entries = [(on_frame(at(a)), dict(spec), a) for a, spec in SHOTS[section]]
        for name, t in clips:
            # The quote clip plays at its own speed from the start of its hole in the slowed narration.
            entries.append((on_frame(lead[section] + t / rate), {"kind": "clip", "src": name, "length": voice.clip_len(name)}, name))
        entries.sort(key=lambda e: e[0])
        shots = []
        for start, spec, anchor in entries:
            if shots and start - shots[-1]["start"] < 0.45:
                raise ValueError(f"{section}: shot {anchor!r} starts {start - shots[-1]['start']:.2f}s after the previous one")
            spec["beat_times"] = [on_frame(at(b) - start) for b in spec.pop("beats", []) if isinstance(b, str)]
            shots.append({"start": start, "anchor": anchor if isinstance(anchor, str) else None, "spec": spec})
        for i, shot in enumerate(shots):
            end = shots[i + 1]["start"] if i + 1 < len(shots) else duration
            shot["duration"] = on_frame(end - shot["start"])
            if shot["spec"]["kind"] == "clip" and shot["duration"] < shot["spec"]["length"]:
                raise ValueError(f"{section}: {shot['anchor']} is cut short ({shot['duration']} < {shot['spec']['length']})")
        sections.append({"id": section, "start": playhead, "duration": duration, "lead": lead[section], "shots": shots})
        playhead = on_frame(playhead + duration)
    require_unique_visuals(sections)
    data = {"duration": playhead, "voice_rate": rate, "sections": sections}
    (PROJECT / "build/timeline.json").write_text(json.dumps(data, indent=2) + "\n")
    return data


if __name__ == "__main__":
    prepare()
