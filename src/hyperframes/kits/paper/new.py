"""Scaffold a paper-mode video project.

    python3 src/hyperframes/kits/paper/new.py <slug> [--aspect h|v] [--title "..."] [--badge "Code Nik"] [--demo]

Creates src/hyperframes/videos/<slug>/ (hyperframes.json, package.json, meta.json, build/paper.json, build/voice.py,
build/shotlists/01-hook.json, assets/fonts) and input/<slug>/ (facts.md, script.txt, shots.md).
--demo builds the kit gallery instead: no voice, every component once, from footage already in the repo. It is the kit's test.
"""
import argparse, json, shutil
from pathlib import Path

KIT = Path(__file__).resolve().parent
REPO = KIT.parents[3]
ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("--aspect", choices=["h", "v"], default="h")
ap.add_argument("--title", default=""); ap.add_argument("--badge", default="Code Nik"); ap.add_argument("--demo", action="store_true")
a = ap.parse_args()

P = REPO / "src/hyperframes/videos" / a.slug
if P.exists():
    raise SystemExit(f"{P} exists")
for d in ("build/shotlists", "assets/fonts", "assets/img", "assets/rec", "assets/broll", "assets/voice", "compositions"):
    (P / d).mkdir(parents=True, exist_ok=True)

(P / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
    "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
    "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}}, indent=2))
pv = "hyperframes@0.8.212"
(P / "package.json").write_text(json.dumps({"name": a.slug, "private": True, "type": "module", "scripts": {
    "dev": f"npx --yes {pv} preview", "check": f"npx --yes {pv} check", "render": f"npx --yes {pv} render"}}, indent=2))
(P / "meta.json").write_text(json.dumps({"id": a.slug, "name": a.slug}))
for f in ("tinos-latin-700-normal.woff2", "fraunces-latin-wght-normal.woff2", "dm-sans-latin-500-normal.woff2", "dm-sans-latin-700-normal.woff2", "antonio-latin-700-normal.woff2", "jetbrains-mono-latin-400-normal.woff2", "jetbrains-mono-latin-700-normal.woff2"):
    shutil.copy(REPO / "src/assets/fonts" / f, P / "assets/fonts" / f)
cfg = {"title": a.title or a.slug, "aspect": a.aspect, "voice": None if a.demo else "assets/voice/vo.wav", "lead": 0.05, "tail": 0.8,
       "badge": {"name": a.badge, "img": None}, "accent": "#6d70f6", "musicVolume": 0.25}
(P / "build/paper.json").write_text(json.dumps(cfg, indent=2))

if a.demo:
    shutil.copy(REPO / "src/assets/footage/claude-statusline-short.mp4", P / "assets/rec/demo.mp4")
    for f in ("terminal.png", "maccy.png", "amphetamine.png"):
        shutil.copy(REPO / "src/hyperframes/assets/icons" / f, P / "assets/img" / f)
    A = [  # look A: phrase cards, recording with punch-in + spotlight, proof, bars, keycaps
        {"type": "phrase", "text": "I think I just found", "at": 0},
        {"type": "phrase", "text": "Terminal", "icon": "assets/img/terminal.png", "at": 1.2},
        {"type": "phrase", "text": "is that it's *modular*", "at": 2.4},
        {"type": "phrase", "text": "is in a *toxic* relationship", "color": "green", "at": 3.6},
        {"type": "phrase", "text": "Scrolling *up* is *up* ↑", "color": "blue", "at": 4.8},
        {"type": "phrase", "text": "like every other one", "icons": ["assets/img/terminal.png", "assets/img/maccy.png", "assets/img/amphetamine.png"], "at": 6.0},
        {"type": "ui", "src": "assets/rec/demo.mp4", "from": 4, "at": 7.6,
         "cam": [{"at": 1.0, "rect": [200, 1380, 1500, 240]}, {"at": 4.6, "rect": "full"}],
         "spot": [{"at": 1.9, "rect": [205, 1436, 2290, 52], "until": 3.2}, {"at": 3.2, "rect": [205, 1512, 2290, 58], "until": 4.5}]},
        {"type": "phrase", "text": "there is no such option", "mute": True, "at": 13.4},
        {"type": "bars", "at": 14.6},
        {"type": "phrase", "text": "until *now*.", "at": 15.4},
        {"type": "proof", "src": "assets/rec/demo.mp4", "from": 20, "at": 16.6, "over": [{"keys": "cmd + opt + v", "at": 0.3}]},
        {"type": "proof", "src": "assets/rec/demo.mp4", "from": 30, "at": 19.2, "push": 1, "over": [{"pill": "Terminal", "logo": "assets/img/terminal.png", "at": 0.3}]},
        {"type": "proof", "src": "assets/img/terminal.png", "fit": "contain", "at": 21.6, "over": [{"cap": "a still, contained on paper"}]},
    ]
    B = [  # look B: card panels
        {"type": "panel", "at": 0, **({} if a.aspect == "v" else {"tile": {"src": "assets/rec/demo.mp4", "from": 8}}), "cards": [
            {"kind": "option", "label": "Option 1", "title": "Built-in way", "rows": [
                {"icon": "terminal", "text": "Open Terminal"}, {"icon": "keyboard", "text": "Type a command"}, {"icon": "clock", "text": "Leave it running"}, {"icon": "circle-help", "text": "Hope it works"}]},
            {"kind": "option", "label": "Option 2", "title": "Paid apps", "rows": [
                {"icon": "credit-card", "text": "Pay for each one"}, {"icon": "package", "text": "Install five apps"}, {"icon": "zap", "text": "Five menu bar icons"}, {"icon": "eye", "text": "Keep them updated"}]}]},
        {"type": "panel", "at": 5, "tile": {"src": "assets/rec/demo.mp4", "from": 16}, "cards": [
            {"kind": "pills", "rows": ["No subscription", "No account", "No tracking", "One menu bar icon"]}]},
        {"type": "panel", "at": 10, "cards": [
            {"kind": "verdict", "good": {"text": "Doing it all with", "logo": "assets/img/terminal.png", "logoText": "one app"}, "bad": ["Five paid apps", "Terminal commands"]}]},
        {"type": "panel", "at": 15, **({} if a.aspect == "v" else {"tile": {"src": "assets/img/maccy.png"}}), "cards": [
            {"kind": "stat", "label": "On GitHub", "title": "Downloads", "value": 115000, "sub": "installs so far", "bars": [2, 3, 3, 5, 6, 6, 8, 9, 11, 12, 14, 17], "chip": "Free and open source"},
            {"kind": "stat", "label": "Replaced", "title": "Paid apps", "value": 12, "sub": "by one menu bar icon", "bars": [12, 9, 7, 5, 3, 1], "chip": "You pay for *0*"}]},
        {"type": "panel", "at": 20, "badge": None, "cards": [
            {"kind": "reveal", "logo": "assets/img/terminal.png", "logoText": "Terminal", "text": "One icon doing the job of a dozen paid apps"}]},
    ]
    (P / "build/shotlists/01-look-a.json").write_text(json.dumps({"title": "Look A: phrase cards", "dur": 24, "shots": A}, indent=1))
    (P / "build/shotlists/02-look-b.json").write_text(json.dumps({"title": "Look B: card panels", "dur": 24.5, "shots": B}, indent=1))
    print(f"created the gallery at {P.relative_to(REPO)}; now: python3 src/hyperframes/kits/paper/assemble.py {P.relative_to(REPO)}")
    raise SystemExit

(P / "build/shotlists/01-hook.json").write_text(json.dumps({"title": "Hook", "shots": [
    {"type": "phrases", "lines": ["<first spoken words>", "<next 2-6 words, one *accent* word>"]},
    {"type": "ui", "at": "<words when the app first shows>", "src": "assets/rec/<take>.mp4", "from": 0,
     "cam": [{"at": "<words>", "rect": [0, 0, 800, 500]}], "spot": [{"at": "<words>", "rect": [0, 0, 800, 60], "until": "<words>"}]}]}, indent=1))
# voice: the shared template, with the grouped-take settings that fixed the "glitchy joins" (fable-5-2-short, 2026-11-10)
v = (REPO / "src/hyperframes/kits/explainatory-motion/voice_template.py").read_text().replace("__SLUG__", a.slug)
for old, new in (("GROUP = 220", "GROUP = 170"), ("GAP_S = 0.1", "GAP_S = 0.25"), ("ATEMPO = 1.1", "ATEMPO = 1.0"), ("(explainatory-motion)", "(paper-mode)")):
    assert old in v, old
    v = v.replace(old, new)
(P / "build/voice.py").write_text(v)
(REPO / "input" / a.slug).mkdir(parents=True, exist_ok=True)
for f, txt in (("script.txt", "## vo\n<the whole spoken script, one section; see .claude/skills/paper-mode/script.md>\n"),
               ("facts.md", f"# {a.title or a.slug}: facts\n\nEvery tool claim, checked in the installed app: what it does, where the setting is, free or paid, version. [V] verified, [S] secondary.\n"),
               ("shots.md", "# Shot list for recording\n\nOne line per recording or clip the script needs: script words, what is on screen, which row gets spotlit, file name.\n")):
    if not (REPO / "input" / a.slug / f).exists():
        (REPO / "input" / a.slug / f).write_text(txt)
print(f"created {P.relative_to(REPO)} ({'1080x1920' if a.aspect == 'v' else '1920x1080'}) and input/{a.slug}/")
