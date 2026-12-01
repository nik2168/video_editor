"""Story-mode asset rules (user, 2026-11-08). Call check(S, root) from the video's shot generator before writing JSON.

    import sys; sys.path.insert(0, str(ROOT.parents[1] / "kits/story")); from rules import check
    check(S, ROOT)   # S = {section_id: [[cue, type, {opts}], ...]}, ROOT = the video project folder

- every b-roll clip, meme clip, meme still and cutout ONCE per video (user, 2026-11-19); a repeat that is really
  necessary must be named in check(..., allow={"broll/x"}) and is then capped at 2
- never the surprised-Pikachu or the third-world-skeptical-kid meme
- b-roll must exist, and its CREDITS.md line must not carry an AI-generated / CGI tag (real footage only)
"""
import json
import re
from collections import Counter
from pathlib import Path

MAX_USES = 1
BANNED = ("pikachu", "skeptical")
FAKE = ("ai generated", "3d", "animation", "cartoon", "render", "cgi", "animated")


def uses(S):
    n = Counter()
    for shots in S.values():
        for _, typ, o in shots:
            if "bv" in o: n["broll/" + o["bv"]] += 1
            if "gv" in o: n["gif/" + o["gv"]["src"]] += 1
            if typ == "mm" and o.get("img"): n[o["img"]] += 1
            for c in o.get("co", []): n[c["img"]] += 1
    return n


def check(S, root, extra_banned=(), allow=()):
    root = Path(root)
    n = uses(S)
    over = {k: v for k, v in n.items() if v > (2 if k in allow else MAX_USES)}
    assert not over, f"assets used more than {MAX_USES}x: {over}"
    blob = json.dumps(list(S.values()), ensure_ascii=False).lower()
    bad = [b for b in BANNED if b in blob]
    assert not bad, f"banned memes in the shot lists: {bad}"
    words = [w for w in extra_banned if re.search(w, blob, re.I)]
    assert not words, f"banned words on screen: {words}"
    credits = (root / "assets/broll/CREDITS.md")
    lines = credits.read_text().lower().splitlines() if credits.exists() else []
    for k in n:
        if not k.startswith("broll/"):
            continue
        name = k[6:]
        assert (root / f"assets/{k}.mp4").exists(), f"missing b-roll: {name}"
        line = next((l for l in lines if l.startswith(f"- {name}.mp4:")), "")
        assert line, f"b-roll {name} has no CREDITS.md line (log source + licence)"
        assert not any(f in line for f in FAKE), f"b-roll {name} is tagged AI/CGI in CREDITS.md: real footage only"
    return n


if __name__ == "__main__":  # self-check
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "assets/broll").mkdir(parents=True)
        (Path(d) / "assets/broll/a.mp4").write_bytes(b"")
        (Path(d) / "assets/broll/CREDITS.md").write_text("- a.mp4: Mixkit 1 (real footage)\n")
        ok = {"s1": [[0, "blank", {"bv": "a"}], ["x", "blank", {"bv": "a"}]]}
        assert check(ok, d, allow={"broll/a"})["broll/a"] == 2
        for bad in (ok, {"s1": [[0, "blank", {"bv": "a"}]] * 3},
                    {"s1": [[0, "blank", {"co": [{"img": "m/co-surprised-pikachu.png"}]}]]}):
            try:
                check(bad, d)
                raise SystemExit("rule not enforced")
            except AssertionError:
                pass
        (Path(d) / "assets/broll/CREDITS.md").write_text("- a.mp4: Pixabay 1 (man, ai generated)\n")
        try:
            check(ok, d)
            raise SystemExit("AI stock not caught")
        except AssertionError:
            pass
    print("rules ok")
