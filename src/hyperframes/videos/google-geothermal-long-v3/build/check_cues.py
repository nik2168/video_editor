"""Check every shot-list cue phrase against the section's script text, before whisper ever runs.

assemble.py resolves a cue by finding its words in the transcript, and warns-but-continues when it
cannot, so a typo'd cue silently parks a shot at the previous shot's time. The script is the ground
truth for what gets spoken, so a cue that isn't in the script can never resolve.
Note it cannot catch everything: whisper rewrites spoken numerals in its own style ("thirty day"
comes back as "30-day", "396" as "three hundred and ninety-six"), and that style changes whenever a
section is re-voiced, because the whole wav is decoded again with different context. So a cue that
contains a number can pass here and still fail in assemble.py. Anchor cues on words, not numerals.
usage: python3 build/check_cues.py
"""
import json
import re
import sys
from pathlib import Path

B = Path(__file__).parent
SCRIPT = B.parents[4] / "input/google-geothermal-long-v3/script.md"

norm = lambda t: re.sub(r"[^a-z0-9' ]", " ", t.lower()).split()


def script_sections() -> dict[str, str]:
    out, cur = {}, None
    for line in SCRIPT.read_text().splitlines():
        if m := re.match(r"##\s+(\S+)", line):
            cur = m.group(1); out[cur] = ""
        elif cur and line.strip() and not line.startswith("#"):
            out[cur] = (out[cur] + " " + line.strip()).strip()
    return out


def cues(node, found=None):
    """Every cue string in a shot list: the shot cue itself plus any nested at/out field."""
    found = [] if found is None else found
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("at", "out", "hlAt") and isinstance(v, str):
                found.append(v)
            else:
                cues(v, found)
    elif isinstance(node, list):
        for v in node:
            cues(v, found)
    return found


bad = 0
for sec in json.loads((B / "sections.json").read_text()):
    sid = sec["id"]
    words = norm(script_sections()[sid].replace("[beat]", ""))
    shots = json.loads((B / f"shotlists/{sid}.json").read_text())
    todo = [s[0] for s in shots if isinstance(s[0], str)] + cues([s[2] for s in shots])
    for cue in todo:
        phrase = re.sub(r"[|#].*$", "", cue.lstrip("^")).strip()
        if not phrase or re.fullmatch(r"-?[\d.]+", phrase):
            continue  # a number is an offset in seconds, not a phrase
        p = norm(phrase)
        if not any(words[i:i + len(p)] == p for i in range(len(words) - len(p) + 1)):
            print(f"  {sid}: cue not in the script -> {cue!r}")
            bad += 1
print(f"{bad} unresolvable cue(s)" if bad else "every cue phrase is in the script")
sys.exit(1 if bad else 0)
