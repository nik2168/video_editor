"""CC track for YouTube: output/<slug>/<slug>.en.srt from the medium.en words of every section (+ each section's start
offset in sections.timeline.json) and the quote clips' own words. Known whisper mishears are fixed to the script spelling.
usage: python3 build/srt.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = ROOT.name
OUT = ROOT.parents[3] / "output/weight-space-60s-v2/weight-space-60s-v2.en.srt"
FIX = []
# whisper mishears of this voice, fixed on the word list (they can straddle two cues): (heard tokens, script text)
TOKFIX = []

# same-length fixes where only whisper's punctuation/case drifted: (heard tokens, script tokens), timings kept
SEQFIX = [("Weightspace Programming", "Weight-Space Programming,"), ("coin", "Qwen"), ("Old Zeros,", "all zeros,"), ("breakout playing", "Breakout-playing"), ("seventeen,", "517,"), ("all zero's", "all zeros,"), ("While", "while"), ("Normally", "Normally,"), ("But here an", "But here, an"), ("model after", "model, after"), ("steps scored", "steps, scored")]


def tokfix(words):
    for heard, said in SEQFIX:
        h, sd = heard.split(), said.split()
        for i in range(len(words) - len(h) + 1):
            if [w["text"] for w in words[i:i + len(h)]] == h:
                for w, t in zip(words[i:i + len(h)], sd):
                    w["text"] = t
    out, i = [], 0
    while i < len(words):
        for heard, said in TOKFIX:
            n = len(heard)
            if [w["text"] for w in words[i:i + n]] == heard:
                out.append({"text": said, "start": words[i]["start"], "end": words[i + n - 1]["end"]}); i += n; break
        else:
            out.append(words[i]); i += 1
    return out
# quote clips: one cue per line, timed by each source clip's length (this project has none)
CLIPS = {}


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def cues(words, max_words=8, max_chars=42):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = " ".join(x["text"] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if (len(cur) >= max_words or len(text) >= max_chars or re.search(r"[.?!]$", w["text"])
                or (nxt and nxt["start"] - w["end"] > 0.6) or not nxt):
            out.append([cur[0]["start"], cur[-1]["end"], text]); cur = []
    return out


rows = {r["id"]: r for r in json.loads((ROOT / "build/sections.timeline.json").read_text())}
items = []
for s in json.loads((ROOT / "build/sections.json").read_text()):
    sid, off = s["id"], rows[s["id"]]["start"] + s["pre"]
    med = ROOT / f"assets/voice/{sid}-words.medium.en.json"
    words = json.loads((med if med.exists() else ROOT / f"assets/voice/{sid}-words.json").read_text())
    if sum(bool(re.search(r"[.,?!]$", w["text"])) for w in words) < len(words) / 25:  # medium.en sometimes drops all punctuation
        words = json.loads((ROOT / f"assets/voice/{sid}-words.json").read_text())
    words = tokfix(words)
    for a, b, text in cues(words):
        for pat, rep in FIX:
            text = re.sub(pat, rep, text)
        items.append([a + off, b + off, text])
items.sort()
OUT.write_text("".join(f"{i}\n{ts(a)} --> {ts(min(b, items[i][0] - 0.02) if i < len(items) else b)}\n{t}\n\n" for i, (a, b, t) in enumerate(items, 1)))
print(OUT, len(items), "cues")
