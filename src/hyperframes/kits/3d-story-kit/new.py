"""Scaffold a 3d-story video: the editable project in src/hyperframes/videos/<slug>/ and its deliverables in videos/<slug>/.

  python3 src/hyperframes/kits/3d-story-kit/new.py <slug> --title "Video title" --voice <name in src/assets/voices>
        [--recordings <repo path of own footage>] [--from-example m1-air-still-good]

Never overwrites: it stops if the project folder exists, and keeps any deliverable file already there.
--from-example copies that example's shots.py, modes and video.json (renamed to <slug>) for study or a remake.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

KIT = Path(__file__).resolve().parent
REPO = KIT.parents[3]
CONFIG = {
    "evidence.json": "[]\n",
    "clips.md": "# Official quote clips and event footage\n\n| file | dur | words | source URL | source in-out | notes |\n|---|---|---|---|---|---|\n",
    "memes.md": "# HD memes (>= 1080 px short side)\n\n| file | beat | res | dur | source URL (t in-out) | uploader / licence | key | notes |\n|---|---|---|---|---|---|---|---|\n",
    "models.md": "# 3D models\n\n| file (assets/three/models) | what | source URL | author | licence | credit line |\n|---|---|---|---|---|---|\n",
    "sources.md": "# Facts and sources\n\nOne row per claim in the script: claim, exact number/quote, source URL, date checked.\n",
    "CREDITS.md": "# Credits\n\n## Official footage\n\n## Source pages\n\n## 3D models\n\n## Memes and photos\n\n## Sound\n\n## Own footage\n",
}


def link(target: Path, at: Path) -> None:
    at.parent.mkdir(parents=True, exist_ok=True)
    if not at.is_symlink():
        at.symlink_to(os.path.relpath(target, at.parent))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--title", required=True)
    ap.add_argument("--voice", required=True, help="folder name under src/assets/voices (wav + txt of the reference)")
    ap.add_argument("--recordings", help="repo path of the user's own footage (default videos/<slug>/assets/footage)")
    ap.add_argument("--from-example")
    a = ap.parse_args()
    proj, deliv = REPO / "src/hyperframes/videos" / a.slug, REPO / "videos" / a.slug
    if proj.exists():
        raise SystemExit(f"{proj} exists: edit it, or pick another slug")

    shutil.copytree(KIT / "template/build", proj / "build")
    shutil.copytree(KIT / "template/film", proj / "film")
    cfg = json.loads((proj / "build/video.json").read_text().replace("SLUG", a.slug).replace("TITLE", a.title).replace("VOICE", a.voice))
    if a.from_example:
        ex = KIT / "examples" / a.from_example
        shutil.copy(ex / "build/shots.py", proj / "build/shots.py")
        for f in (ex / "film").glob("*.js"):
            shutil.copy(f, proj / "film" / f.name)
        cfg = json.loads((ex / "build/video.json").read_text())
        cfg.update(slug=a.slug, title=a.title)
        cfg.pop("delivery", None)
    if a.recordings:
        cfg["recordings"] = a.recordings
    (proj / "build/video.json").write_text(json.dumps(cfg, indent=1, ensure_ascii=False) + "\n")

    for d in ("assets/three/models", "assets/video", "assets/voice", "assets/audio", "renders"):
        (proj / d).mkdir(parents=True, exist_ok=True)
    for d in ("config", "assets/clips", "assets/evidence", "assets/memes", "assets/sfx", "assets/img", "assets/footage", "iterations"):
        (deliv / d).mkdir(parents=True, exist_ok=True)
    link(KIT / "film", proj / "film/kit")
    link(REPO / "src/hyperframes/kits/3d-kit/assets/lib", proj / "assets/lib")
    link(deliv / "assets", proj / "assets/delivery")
    for name, text in CONFIG.items():
        if not (deliv / "config" / name).exists():
            (deliv / "config" / name).write_text(text)
    script = deliv / "script.txt"
    if not script.exists():
        script.write_text((KIT / "template/script.txt").read_text().replace("TITLE", a.title))

    k = "src/hyperframes/kits/3d-story-kit/build"
    print(f"""made {proj.relative_to(REPO)} and {deliv.relative_to(REPO)}
next (from the repo root; read .claude/skills/3d-story-skill/SKILL.md first):
  1. facts in {deliv.relative_to(REPO)}/config/sources.md, script in {script.relative_to(REPO)}  -> GATE: script approved
  2. .venv/bin/python {k}/voice.py src/hyperframes/videos/{a.slug}                    -> GATE: voice approved
  3. shots in build/shots.py, modes in film/modes.js; .venv/bin/python {k}/timing.py src/hyperframes/videos/{a.slug}
  4. .venv/bin/python {k}/cut.py src/hyperframes/videos/{a.slug} --until 60 --name sample  -> GATE: look approved""")


if __name__ == "__main__":
    main()
