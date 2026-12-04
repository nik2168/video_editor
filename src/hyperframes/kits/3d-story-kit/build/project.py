"""Load one 3d-story video: its folder, its build/video.json and its build/shots.py.

Every kit script takes the video's project folder as its FIRST argument:
    .venv/bin/python src/hyperframes/kits/3d-story-kit/build/<script>.py src/hyperframes/videos/<slug> [args...]
Importing this module removes that argument, so each script parses the rest as usual.

Paths in video.json are relative to the repo root (an absolute path is used as is).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
KIT = Path(__file__).resolve().parents[1]

if len(sys.argv) < 2 or not (Path(sys.argv[1]) / "build/video.json").exists():
    sys.exit("first argument must be a 3d-story project folder with build/video.json, e.g. src/hyperframes/videos/<slug>")
PROJECT = Path(sys.argv.pop(1)).resolve()
CFG = json.loads((PROJECT / "build/video.json").read_text())
SLUG = CFG["slug"]


def repo_path(value: str) -> Path:
    return REPO / value  # an absolute value replaces REPO


DELIVERY = repo_path(CFG.get("delivery", f"videos/{SLUG}"))         # deliverables, script, config, source assets
ITER = repo_path(CFG["iterations"]) if "iterations" in CFG else DELIVERY / "iterations"
RECORDINGS = repo_path(CFG.get("recordings", f"videos/{SLUG}/assets/footage"))  # own footage, used by cam shots
CLIPS = DELIVERY / CFG.get("clips_dir", "assets/clips")              # official quote clips + muted event footage
VOICE_DIR = repo_path(CFG["voice_dir"]) if "voice_dir" in CFG else PROJECT / "assets/voice"
AUDIO = PROJECT / "assets/audio"
SCRIPT = DELIVERY / "script.txt"
FPS = 30

V = CFG.get("voice", {})
VOICE_RATE = V.get("rate", 1.0)
LEADS, TAILS = CFG.get("leads", {}), CFG.get("tails", {})
LEAD, TAIL = CFG.get("lead", 0.55), CFG.get("tail", 1.25)

sys.path.insert(0, str(PROJECT / "build"))
import shots as SHOTS_MODULE  # noqa: E402  the video's own shot list

SHOTS = SHOTS_MODULE.SHOTS
CLIP_META = getattr(SHOTS_MODULE, "CLIP_META", {})
CHAPTERS = getattr(SHOTS_MODULE, "CHAPTERS", {})


def source(spec: dict) -> Path:
    """File behind a footage or meme shot."""
    k, src = spec["kind"], spec["src"]
    if k == "clip":
        return CLIPS / f"{src}.mp4"
    if k in ("apple", "event"):  # muted official event footage ("apple" is the m1 name)
        return CLIPS / src
    if k == "meme":
        return DELIVERY / "assets/memes" / src
    if src.startswith("@"):  # a prepared (masked/cropped) copy inside the project
        return PROJECT / "assets/video" / src[1:]
    return RECORDINGS / src


def timeline() -> dict:
    return json.loads((PROJECT / "build/timeline.json").read_text())
