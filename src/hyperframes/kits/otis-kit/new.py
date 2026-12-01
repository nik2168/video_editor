"""Scaffold an Otis video project.

    python3 src/hyperframes/kits/otis-kit/new.py <slug> [--title "..."] [--demo]

Creates src/hyperframes/videos/<slug>/ (hyperframes.json, package.json, meta.json, build/otis.json, build/voice.py,
build/shotlists/01-hook.json, assets/) and videos/<slug>/ (script.txt, config/facts.md, config/shots.md, assets, thumbnails, iterations).
--demo builds the kit showreel instead: no voice, every shot type once, from footage already in the repo. It is the kit's test.
"""
import argparse, json, shutil, subprocess
from pathlib import Path

KIT = Path(__file__).resolve().parent
REPO = KIT.parents[3]
ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("--title", default=""); ap.add_argument("--demo", action="store_true")
a = ap.parse_args()

P = REPO / "src/hyperframes/videos" / a.slug
if P.exists():
    raise SystemExit(f"{P} exists")
for d in ("build/shotlists", "assets/fonts", "assets/img", "assets/rec", "assets/memes", "assets/voice", "assets/music", "assets/sfx"):
    (P / d).mkdir(parents=True, exist_ok=True)
(P / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
    "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
    "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}}, indent=2))
pv = "hyperframes@0.8.212"                                    # same pin as the paper kit
(P / "package.json").write_text(json.dumps({"name": a.slug, "private": True, "type": "module", "scripts": {
    "dev": f"npx --yes {pv} preview", "check": f"npx --yes {pv} check", "render": f"npx --yes {pv} render"}}, indent=2))
(P / "meta.json").write_text(json.dumps({"id": a.slug, "name": a.slug}))
for f in ("dm-sans-latin-500-normal.woff2", "dm-sans-latin-700-normal.woff2"):
    shutil.copy(REPO / "src/assets/fonts" / f, P / "assets/fonts" / f)
shutil.copy(KIT / "mark.svg", P / "assets/img/otis-mark.svg"); shutil.copy(KIT / "mark-white.svg", P / "assets/img/otis-mark-white.svg")
(P / "build/otis.json").write_text(json.dumps({"v": 2, "title": a.title or a.slug, "voice": None if a.demo else "assets/voice/vo.wav", "lead": 0.05, "tail": 0.8, "musicVolume": 0.5 if a.demo else 0.2}, indent=2))
rel = P.relative_to(REPO)

if a.demo:
    SRC = REPO / "backup/recordings/5-mac-apps"                # recordings: see backup/recordings/INDEX.md
    for f in ("vorssaint-finder", "vorssaint-mouse", "tendedero-text"):
        src = next((SRC / "screen").glob(f + "__*.mov"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c", "copy", "-an", str(P / f"assets/rec/{f}.mp4")], check=True)
    shutil.copy(SRC / "extras/rec/vorssaint-mixer-panel.mp4", P / "assets/rec/vorssaint-mixer-panel.mp4")
    T = REPO / "src/hyperframes/thumbnails/5-mac-apps-otis"
    for f in ("finder.png", "vorssaint.png", "thock.png", "daypad.png", "tendedero.png", "cleanmymac.png"):
        shutil.copy(T / f, P / "assets/img" / f)
    shutil.copy(SRC / "extras/music/bed.wav", P / "assets/music/bed.wav")       # Lobby Time (CC-BY), the bed already cleared for Otis
    shutil.copy(REPO / "src/assets/memes/reaction/futurama-fry.jpg", P / "assets/memes/fry.jpg")
    shutil.copy(REPO / "src/assets/memes/video/reaction/mr-bean-waiting.mp4", P / "assets/memes/waiting.mp4")
    I = lambda *n: [f"assets/img/{x}.png" for x in n]
    WIN = [678, 102, 1542, 1488]                               # the Settings window inside the 2880x1800 take
    A = [
        {"type": "cap", "at": 0, "every": 1.15, "lines": ["your mac", "is lying to you"]},
        {"type": "icons", "at": 2.5, "icons": I("finder", "thock", "daypad", "tendedero")},
        {"type": "mascot", "at": 4.3, "move": "shake", "text": "seriously?"},
        {"type": "meme", "at": 6.3, "src": "assets/memes/fry.jpg"},
        {"type": "cap", "at": 7.8, "every": 1.1, "bg": "grad", "lines": ["so i found", "one _app_"]},
        {"type": "icons", "at": 10.0, "bg": "grad", "hero": "assets/img/vorssaint.png", "icons": I("finder", "thock", "daypad", "tendedero", "cleanmymac")},
    ]
    B = [
        {"type": "float", "at": 0, "src": "assets/rec/vorssaint-finder.mp4", "from": 0, "crop": WIN, "spot": [{"at": 1.4, "rect": [700, 480, 360, 64]}]},
        {"type": "float", "at": 3.4, "in": "cut", "src": "assets/rec/vorssaint-finder.mp4", "from": 6, "crop": WIN,
         "cam": [{"at": 0.3, "rect": [1118, 222, 1090, 740]}, {"at": 3.7, "rect": "full"}],
         "spot": [{"at": 1.3, "rect": [1135, 240, 1055, 82], "until": 2.6}, {"at": 2.6, "rect": [1138, 825, 1040, 64], "until": 3.6}]},
        {"type": "float", "at": 8.0, "bg": "stage-dark", "src": "assets/rec/vorssaint-mixer-panel.mp4",
         "over": [{"keys": "cmd + shift + h", "at": 2.0, "until": 4.2}]},
        {"type": "cap", "at": 13.2, "every": 1.2, "bg": "blur", "src": "assets/rec/vorssaint-mouse.mp4", "from": 4, "lines": ["one small thing", "nobody tells you"]},
        {"type": "float", "at": 15.7, "w": 0.74, "src": "assets/rec/tendedero-text.mp4", "from": 5,
         "cam": [{"at": 0.0, "d": 0.01, "rect": "full", "tilt": [8, -18]}, {"at": 0.7, "d": 1.2, "rect": "full"}]},
    ]
    C = [
        {"type": "keys", "at": 0, "keys": "opt + shift + up"},
        {"type": "cap", "at": 2.0, "every": 1.3, "lines": ["this got long", "the rest, fast"]},
        {"type": "meme", "at": 4.7, "src": "assets/memes/waiting.mp4"},
        {"type": "mascot", "at": 6.9, "move": "nod", "text": "that's the kit"},
    ]
    D = [
        {"type": "icons", "at": 0, "chain": True, "icons": I("finder", "thock", "daypad")},
        {"type": "icons", "at": 3.6, "icons": I("thock", "vorssaint", "daypad"), "focus": [{"i": 0, "at": 1.0}, {"i": 2, "at": 2.2}]},
        {"type": "float", "at": 7.4, "device": "mac", "src": "assets/rec/vorssaint-finder.mp4", "from": 2, "start": "screen", "cam": [{"at": 0.8, "rect": "full"}, {"at": 2.6, "rect": [1500, 0, 1380, 560]}]},
        {"type": "float", "at": 12.2, "full": True, "src": "assets/rec/vorssaint-mouse.mp4", "from": 2},
    ]
    for n, title, dur, sh in (("01-void", "Void: captions, icons, mascot, meme, orbit", 14.6, A), ("02-stage", "Stage: float, push-in, spotlight, keycaps, blur caption, tilt", 20.0, B),
                              ("03-moves", "Icon chain, icon pan, laptop, full-frame footage", 15.0, D),
                              ("04-end", "Keys, speed-run caption, clip meme, sign-off", 9.5, C)):
        (P / f"build/shotlists/{n}.json").write_text(json.dumps({"title": title, "dur": dur, "shots": sh}, indent=1))
    print(f"created the showreel at {rel}; now: python3 src/hyperframes/kits/otis-kit/assemble.py {rel}")
    raise SystemExit

(P / "build/shotlists/01-hook.json").write_text(json.dumps({"title": "Hook", "shots": [
    {"type": "cap", "lines": ["<first 2-4 spoken words>", "<next words, at most 5 words>"]},
    {"type": "float", "at": "<words when the app first shows>", "src": "assets/rec/<take>.mp4", "from": 0, "crop": [0, 0, 1600, 1000],
     "cam": [{"at": "<words>", "rect": [0, 0, 800, 500]}], "spot": [{"at": "<words>", "rect": [0, 0, 800, 60], "until": "<words>"}]}]}, indent=1))
# voice: the approved Otis take settings (5-mac-apps-otis: even pace per group, ~214 wpm), script read from videos/<slug>/script.txt
v = (KIT / "voice_base.py").read_text()
old = 'SCRIPT = REPO / "input/5-mac-apps-otis/script.txt"'
assert old in v, "otis-kit/voice_base.py changed: fix the SCRIPT line here"
head = "HEAD = 3.5  # silence before the first word of vo.wav: the music-only opening"
assert head in v, "otis-kit/voice_base.py changed: fix the HEAD line here"
strip_old = '''        elif cur and line.strip() and not line.startswith("#"):
            out[cur] = (out[cur] + " " + line.strip()).strip()'''
strip_new = '''        elif cur and line.strip() and not line.startswith("#"):
            # otis script markup is never spoken: [CAP: ..] [JOKE: ..] [GFX: ..] notes and inline "# CONFIRM ..." comments
            line = re.sub(r"\s#\s.*$", "", re.sub(r"(?<!\[)\[[^\[\]]*\](?!\])", "", line))
            out[cur] = (out[cur] + " " + " ".join(line.split())).strip()'''
assert strip_old in v, "otis-kit/voice_base.py changed: fix the markup-strip patch here"
v = v.replace(strip_old, strip_new)
# "A.I." / "O.S." must not end a voice group mid-sentence (m1-air-2027: "mac O.S." | "Monterey" became two takes)
sent_old = [l for l in v.splitlines() if l.startswith("_SENT")][0]
v = v.replace(sent_old, '_SENT = re.compile(r"(?<=[.!?…])[\\"\'”’)\\]]*(?:\\s*\\n\\s*|(?<![A-Z]\\.[A-Z]\\.)\\s+)")   # "A.I." / "O.S." end a sentence only at a script line end').replace(strip_new.splitlines()[-1].replace('" " +', '"\\n" +'), strip_new.splitlines()[-1]).replace('out[cur] + " " + " ".join(line.split())', 'out[cur] + "\\n" + " ".join(line.split())')
# one take per group (user 11-22: never re-record 10 times for pace); pace is only nudged with atempo
v = v.replace("TEMPO_LO, TEMPO_HI = 0.94, 1.08", "TEMPO_LO, TEMPO_HI = 0.92, 1.14").replace("TRIES = 10 ", "TRIES = 1  ")
v = v.replace(head, "HEAD = 0.3  # Otis videos open cold on the voice (the hook's first caption lands in the first second)")
(P / "build/voice.py").write_text(v.replace(old, f'SCRIPT = REPO / "videos/{a.slug}/script.txt"').replace("5-mac-apps-otis (paper-mode)", f"{a.slug} (otis)"))
V = REPO / "videos" / a.slug
for d in ("config", "assets", "thumbnails", "iterations"):
    (V / d).mkdir(parents=True, exist_ok=True)
for f, txt in (("script.txt", "## ch1\n<the spoken script, one ## section per chapter; see .claude/skills/otis-kit-skill/script.md>\n"),
               ("config/facts.md", f"# {a.title or a.slug}: facts\n\nEvery claim, checked in the installed app: what it does, where the setting is, price, version, size on disk. [V] verified, [S] secondary.\n"),
               ("config/beats.md", f"# {a.title or a.slug}: phrase map\n\nOne row per spoken phrase, approved with the script, before any recording (.claude/skills/otis-kit-skill/beats.md). Check: python3 src/hyperframes/kits/otis-kit/beats.py {a.slug}\n\n| phrase | picture | type | move | source | joke |\n|---|---|---|---|---|---|\n"),
               ("config/shots.md", "# Shot list for recording\n\nOne line per take the script needs: script words, what is on screen, which row gets the spotlight, file name.\n")):
    if not (V / f).exists():
        (V / f).write_text(txt)
print(f"created {rel} and videos/{a.slug}/")
