"""CC track for YouTube: output/<slug>/<slug>.en.srt from the medium.en words of every section (+ each section's start
offset in sections.timeline.json) and the quote clips' own words. Known whisper mishears are fixed to the script spelling.
usage: python3 build/srt.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = ROOT.name
OUT = ROOT.parents[3] / "output/google-geothermal-long/google-geothermal-long-puck-v2.en.srt"  # v2 (2026-11-03); v1 captions stay next to the v1 cut  # the Puck cut sits next to the Russell cut
FIX = [(r"\bFur ?[Vv]oh?'s\b", "Fervo's"), (r"\bFur ?[Vv]oh?\b", "Fervo"), (r"\bFurvo's\b", "Fervo's"), (r"\bFurvo\b", "Fervo"), (r"\bFur Vaux\b", "Fervo"),
       (r"\bPo ?[Hh]ang\b", "Pohang"), (r"\bLardello\b", "Larderello"), (r"\bQuays\b", "Quaise"), (r"\bsuperpower microwave\b", "super-powered microwave"),
       (r"\bcloud week\b", "cloudy week"), (r"\bNevada Desert\b", "Nevada desert"), (r"\bdrill that use\b", "drills that use"),
       (r"\bturns around of its fuel\b", "turns around 45% of its fuel"), (r"\bmore than 10 people\b", "more than a hundred people"),
       (r"\bevery car in factory\b", "every car and factory"), (r"\bit flow through\b", "it flows through"), (r"\bgeothermal look like\b", "geothermal looked like"),
       (r"\bplant costs around\b", "plant cost around"), (r"\bmegawatts\. Well, under\b", "megawatts, well under"), (r"\bAI\b", "A.I."), (r"\bLar de Relo\b", "Larderello"), (r"\bGeothermal through most\b", "Geothermal throws away most"), (r"\bScientists ask the\b", "Scientists asked the"), (r"\bLardurello\b", "Larderello"), (r"\bQuase\b", "Quaise")]
# whisper mishears of this voice, fixed on the word list (they can straddle two cues): (heard tokens, script text)
TOKFIX = []


# same-length fixes where only whisper's punctuation/case drifted: (heard tokens, script tokens), timings kept
SEQFIX = []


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
# quote clips: one cue per line, timed by each source clip's length (montage = the clips back to back, assets/clips/montage.mp4)
CLIPS = {"montage": [("[Bloomberg] In the quest to feed AI data centers,", 2.07), ("[CNBC] There is a power shortage right now.", 1.43),
                     ("[Bloomberg] Part of the puzzle lies beneath our feet.", 2.07), ("[Fox News] The deeper you go into the earth, the hotter it gets.", 2.0),
                     ("[Journey to the Center of the Earth] We're still falling!", 2.8), ("[Fox Business] The next frontier of power.", 1.93)],
         "news-05": [("[CNBC] Your largest agreement to date with Google.", 2.28)],
         "movie-03": [("[The Core, 2003: drilling]", 2.33)]}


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
    shots = json.loads((ROOT / f"build/shots/{sid}.json").read_text())
    for sh in shots:
        if sh["type"] == "qc":  # the subject's own words, as one or two cues over the clip
            t0, t1 = rows[sid]["start"] + sh["t"], rows[sid]["start"] + sh["end"]
            t = t0
            for text, d in CLIPS[sh["clip"]]:
                items.append([t, min(t1, t + d) - 0.05, text]); t += d
items.sort()
OUT.write_text("".join(f"{i}\n{ts(a)} --> {ts(min(b, items[i][0] - 0.02) if i < len(items) else b)}\n{t}\n\n" for i, (a, b, t) in enumerate(items, 1)))
print(OUT, len(items), "cues")
