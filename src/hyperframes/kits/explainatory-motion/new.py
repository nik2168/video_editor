"""Scaffold an explainatory-motion video project.

    python3 src/hyperframes/kits/explainatory-motion/new.py <slug> --aspect v|h [--title "..."] [--velvet "#801628"]

Creates src/hyperframes/videos/<slug>/ (hyperframes.json, package.json, meta.json, build/em.json, build/voice.py,
build/shotlists/01-hook.json template, assets/img/em/ textures + PD money props) and input/<slug>/ (facts.md, script.txt).
--velvet regenerates the velvet wall in another colour.
"""
import argparse, json, shutil, subprocess
from pathlib import Path

KIT = Path(__file__).resolve().parent
REPO = KIT.parents[3]
ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("--aspect", choices=["v", "h"], required=True)
ap.add_argument("--title", default=""); ap.add_argument("--velvet")
a = ap.parse_args()

P = REPO / "src/hyperframes/videos" / a.slug
if P.exists(): raise SystemExit(f"{P} exists")
for d in ("build/shotlists", "assets/img/em", "assets/img/rigs", "assets/voice", "compositions"):
    (P / d).mkdir(parents=True, exist_ok=True)
(REPO / "input" / a.slug).mkdir(parents=True, exist_ok=True)

(P / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
    "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
    "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}}, indent=2))
pv = "hyperframes@0.8.212"
(P / "package.json").write_text(json.dumps({"name": a.slug, "private": True, "type": "module", "scripts": {
    "dev": f"npx --yes {pv} preview", "check": f"npx --yes {pv} check", "render": f"npx --yes {pv} render"}}, indent=2))
(P / "meta.json").write_text(json.dumps({"id": a.slug, "name": a.slug}))
(P / "build/em.json").write_text(json.dumps({"title": a.title or a.slug, "aspect": a.aspect, "voice": "assets/voice/vo-pro.wav",
    "lead": 0.07, "tail": 0.7, "subjects": {"<name>": {"rig": "assets/img/rigs/<name>", "portrait": "assets/img/<name>-portrait.png"}}}, indent=2))
(P / "build/shotlists/01-hook.json").write_text(json.dumps({"title": "Hook", "scenes": [
    {"cue": 0, "set": "stage", "opts": {"subject": "<name>", "bob": ["<word>"]},
     "text": [{"at": "<first words>", "words": "EVERYONE THINKS", "fx": "rise", "slot": "top", "size": 88},
              {"at": "<name word>", "words": "<NAME>", "fx": "drop", "slot": "head", "size": 156}]}]}, indent=1))
for f in ("grain.png", "velvet.jpg", "plank.jpg", "bill.jpg", "dollar1.jpg"):
    shutil.copy(KIT / "tex" / f, P / "assets/img/em" / f)
(P / "assets/img/em/CREDITS.md").write_text((KIT / "tex/CREDITS.md").read_text())

(P / "build/voice.py").write_text((KIT / "voice_template.py").read_text().replace("__SLUG__", a.slug))   # nikhils-personal-voice, v2 settings
for f, txt in (("script.txt", "## vo\n<the whole spoken script, one section; see script.md>\n"), ("facts.md", f"# {a.title or a.slug}: facts\n\nEvery claim: the sentence, the number, the URL, [V] verified at the source or [S] secondary.\n")):
    if not (REPO / "input" / a.slug / f).exists():  # never clobber a script/facts written before scaffolding
        (REPO / "input" / a.slug / f).write_text(txt)

if a.velvet:
    subprocess.run(["uv", "run", "-q", "--with", "pillow", "--with", "numpy", "python", str(KIT / "textures.py"), "--velvet", a.velvet,
                    "--out", str(P / "assets/img/em")], check=True)
print(f"created {P.relative_to(REPO)} ({'1080x1920' if a.aspect == 'v' else '1920x1080'}) and input/{a.slug}/")
