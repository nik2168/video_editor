"""The phrase map: one picture for every spoken phrase, decided before anything is recorded.

    python3 src/hyperframes/kits/otis-kit/beats.py <slug>            check videos/<slug>/config/beats.md against videos/<slug>/script.txt
    python3 src/hyperframes/kits/otis-kit/beats.py <slug> --takes    ... and write the recording list into config/shots.md
    python3 src/hyperframes/kits/otis-kit/beats.py --test            self-check

beats.md is a table, one row per phrase, in script order:
    | phrase | picture | type | move | source | joke |
phrase   the spoken words, exactly; all rows together are the whole script
picture  what the viewer sees, concretely ("the clock reads 3:44, boxed"), and for a take the on-screen state to set up
type     cap float full device keys icons wall loop card meme mascot
move     push pull pan spot hl keys blur settle hold ... ("hold" = deliberately still)
source   rec/<take>.mp4, img/<file>, page:<url>, memes/<file>; "-" for cap, keys, loop, mascot
joke     what the joke is, or empty
"""
import re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
WPM, TYPES = 214, "cap float full device keys icons wall loop card meme mascot".split()
NOSRC = ("cap", "keys", "loop", "mascot")
VAGUE = re.compile(r"\b(b-?roll|stock|generic|abstract|tbd|todo|something|footage)\b|<", re.I)
toks = lambda s: re.findall(r"[a-z0-9$%']+", s.lower().replace("’", "'"))


def spoken(script):
    """the words that are voiced: no headings, # notes, or [markup]"""
    out = []
    for ln in script.splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        out += toks(re.sub(r"\s#\s.*$", "", re.sub(r"\[[^\[\]]*\]", " ", ln)))
    return out


def rows(md):
    out = []
    for ln in md.splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if ln.strip().startswith("|") and len(c) >= 5 and c[0] != "phrase" and not re.fullmatch(r":?-+:?", c[0]):
            out.append(dict(zip(("phrase", "picture", "type", "move", "source", "joke"), c + [""] * 6)))
    return out


def check(script, md):
    R, want, err, warn, i = rows(md), spoken(script), [], [], 0
    if not R:
        return R, ["no rows in the table"], warn
    used, prev, t, last, capw = {}, None, 0.0, 0.0, 0
    for n, r in enumerate(R, 1):
        w = toks(r["phrase"])
        if want[i:i + len(w)] != w:
            err.append(f"row {n}: {r['phrase']!r} is not the next thing said; the script says: {' '.join(want[i:i + 10])!r}")
            return R, err, warn
        i += len(w)
        sec = len(w) / WPM * 60
        for c in ("picture", "type", "move", "source"):
            if not r[c]:
                err.append(f"row {n}: no {c} ({r['phrase'][:40]!r})")
        if r["type"] and r["type"] not in TYPES:
            err.append(f"row {n}: type {r['type']!r}; have {' '.join(TYPES)}")
        if r["type"] not in NOSRC and r["source"] == "-":
            err.append(f"row {n}: a {r['type']} needs a source")
        if sec > 4 and r["move"] in ("", "-", "hold"):
            err.append(f"row {n}: {sec:.1f} s with no move; split it or move the camera ({r['phrase'][:40]!r})")
        if r["source"] not in ("", "-") and r["source"] != prev:
            used.setdefault(r["source"], []).append(n)
        if VAGUE.search(r["picture"]):
            warn.append(f"row {n}: vague picture {r['picture']!r}; name the exact thing on screen")
        if r["type"] == "cap":
            capw += len(w)
            if len(w) > 5:
                warn.append(f"row {n}: {len(w)} words on one caption (at most 5)")
        if r["joke"] not in ("", "-"):
            if t - last > 75:
                warn.append(f"row {n}: {t - last:.0f} s since the last joke (at most 75)")
            last = t
        prev, t = r["source"], t + sec
    if i < len(want):
        err.append(f"no picture from here on: {' '.join(want[i:i + 12])!r} ({len(want) - i} words)")
    err += [f"{s} used in rows {', '.join(map(str, n))}; every asset once (consecutive rows of one take are fine)" for s, n in used.items() if len(n) > 1]
    if t - last > 75:
        warn.append(f"{t - last:.0f} s to the end without a joke (at most 75)")
    if capw / max(1, len(want)) > 0.30:
        warn.append(f"captions carry {100 * capw / len(want):.0f}% of the words (at most 30%)")
    return R, err, warn


def takes(R):
    out, seen = [], {}
    for r in R:
        if r["source"].startswith("rec/"):
            seen.setdefault(r["source"], []).append(r)
    for src, rs in seen.items():
        out.append(f"- [ ] **{src}**" + "".join(f"\n  - “{r['phrase']}”: {r['picture']}" + (f" (joke: {r['joke']})" if r["joke"] not in ("", "-") else "") for r in rs))
    other = sorted({r["source"] for r in R if r["source"] not in ("", "-") and not r["source"].startswith("rec/")})
    return "\n".join(out) + ("\n\n## Not recordings: collect these\n" + "\n".join(f"- [ ] {s}" for s in other) if other else "") + "\n"


def test():
    sc = "## ch1\n# note\nFour tabs turns it into a jet engine. [JOKE: x] # CONFIRM it\nSo I found one app.\n"
    ok = "| phrase | picture | type | move | source | joke |\n|---|---|---|---|---|---|\n| Four tabs turns it into | the fourth tab opens | float | push | rec/tabs.mp4 | |\n| a jet engine. | notification: cleared for takeoff | float | hl | rec/tabs.mp4 | takeoff |\n| So I found one app. | the words | cap | - | - | |\n"
    assert check(sc, ok)[1] == [], check(sc, ok)[1]
    bad = lambda a, b: check(sc, ok.replace(a, b))
    assert "not the next thing said" in bad("a jet engine.", "a plane.")[1][0]
    assert "no picture from here on" in bad("| So I found one app. | the words | cap | - | - | |\n", "")[1][0]
    assert "no picture" in bad("the fourth tab opens", "")[1][0]
    assert "needs a source" in bad("rec/tabs.mp4 | takeoff", "- | takeoff")[1][0]
    assert "vague" in bad("the fourth tab opens", "some stock clip")[2][0]
    twice = ok.replace("cap | - | - |", "float | push | rec/tabs.mp4 |").replace("float | hl | rec/tabs.mp4", "cap | - | -")
    assert any("every asset once" in e for e in check(sc, twice)[1])
    long = " ".join(["word"] * 16)
    assert "with no move" in check(long, f"| {long} | x | float | hold | rec/a.mp4 | |\n")[1][0]
    assert "rec/tabs.mp4" in takes(rows(ok)) and takes(rows(ok)).count("- [ ]") == 1
    print("beats.py: ok")


if __name__ == "__main__":
    if "--test" in sys.argv:
        test(); raise SystemExit
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    V = REPO / "videos" / sys.argv[1]
    R, err, warn = check((V / "script.txt").read_text(), (V / "config/beats.md").read_text())
    print(f"{len(R)} phrases, {sum(r['type'] == 'cap' for r in R)} captions, {sum(r['joke'] not in ('', '-') for r in R)} jokes, {len({r['source'] for r in R if r['source'].startswith('rec/')})} takes to record")
    for x in err:
        print("  FAIL", x)
    for x in warn:
        print("  warn", x)
    if "--takes" in sys.argv and not err:
        f, mark = V / "config/shots.md", "<!-- beats.py: everything below is regenerated -->"
        head = f.read_text().split(mark)[0].rstrip() if f.exists() else "# Recordings"
        f.write_text(f"{head}\n\n{mark}\n{takes(R)}")
        print(f"wrote {f.relative_to(REPO)}")
    raise SystemExit(1 if err else 0)
