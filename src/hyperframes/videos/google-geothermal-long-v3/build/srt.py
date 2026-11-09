"""CC track for YouTube: output/<slug>/<slug>.en.srt from the medium.en words of every section (+ each section's start
offset in sections.timeline.json) and the quote clips' own words. Known whisper mishears are fixed to the script spelling.
usage: python3 build/srt.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = ROOT.name
OUT = ROOT.parents[3] / "output/google-geothermal-long-v3/google-geothermal-long-v3.en.srt"  # v3 sits in its own upload folder
# Mishears of the v3 voice (Qwen clone of mark-el-6s), measured by diffing each section's medium.en
# transcript against input/google-geothermal-long-v3/script.md. Numerals are whisper's own styling,
# so they are normalised back to how the script writes them.
FIX = [(r"\bFur ?[Vv]oh?'s\b", "Fervo's"), (r"\bFur ?[Vv]oh?\b", "Fervo"), (r"\bFurvo's\b", "Fervo's"), (r"\bFurvo\b", "Fervo"),
       (r"\bPo ?[Hh]ang\b", "Pohang"), (r"\bLardello\b", "Larderello"), (r"\bLar de Relo\b", "Larderello"), (r"\bLardurello\b", "Larderello"),
       (r"\bAI\b", "A.I."),
       # dropped or swapped words
       (r"\bThe catches that\b", "The catch is that"), (r"\bcomputers that never get switched\b", "computers that never gets switched"),
       (r"\bpeople ask the obvious\b", "people asked the obvious"), (r"\bgeothermal look like\b", "geothermal looked like"),
       (r"\bmegawatt units started selling\b", "megawatt unit started selling"), (r"\bAmazon 1\b", "Amazon one"),
       # whisper's numeral styling -> the script's
       (r"\b5 400\b", "5,400"), (r"\b7 000\b", "7,000"), (r"\b3 000\b", "3,000"),
       (r"\btwenty twenty eight\b", "2028"), (r"\btwenty twenty one\b", "2021"), (r"\btwenty thirty three\b", "2033"),
       (r"\bthree hundred (and )?ninety[- ]six\b", "396"), (r"\bone hundred fifteen\b", "115"),
       (r"\bthirty three megawatt\b", "33 megawatt"), (r"\bfive hundred megawatts\b", "500 megawatts"),
       (r"\bthree gigawatts\b", "3 gigawatts"), (r"\btwenty one\b", "21"), (r"\bthirty day test\b", "30-day test")]
# whisper mishears of this voice, fixed on the word list (they can straddle two cues): (heard tokens, script text)
TOKFIX = [  # collapse multi-token mishears; these run on the word list, so they survive a cue line break
    (["twenty", "twenty", "eight."], "2028."), (["twenty", "twenty", "eight,"], "2028,"),
    (["twenty", "twenty", "one,"], "2021,"), (["twenty", "thirty", "three,"], "2033,"),
    (["three", "hundred", "and", "ninety-six"], "396"), (["three", "hundred", "ninety", "six"], "396"),
    (["one", "hundred", "fifteen"], "115"), (["thirty", "three"], "33"), (["five", "hundred"], "500"),
]


# same-length fixes where only whisper's punctuation/case drifted: (heard tokens, script tokens), timings kept
SEQFIX = [  # same-length word swaps, also applied before the cues are split
    ("megawatt units started", "megawatt unit started"), ("Amazon 1,", "Amazon one,"),
    ("never get switched", "never gets switched"), ("people ask the", "people asked the"),
    ("geothermal look like", "geothermal looked like"),
]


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
