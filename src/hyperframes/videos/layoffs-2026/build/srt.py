"""CC track for YouTube: output/<slug>/<slug>.en.srt from the medium.en words of every section (+ each section's start
offset in sections.timeline.json) and the quote clips' own words. Known whisper mishears are fixed to the script spelling.
usage: python3 build/srt.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = ROOT.name
OUT = ROOT.parents[3] / f"output/{SLUG}/{SLUG}.en.srt"
FIX = [(r"\bDAO\b", "Dow"), (r"\bAngie\b", "Angi"), (r"\bInnoData\b", "Innodata"), (r"\bteam lease\b", "TeamLease"), (r"\bA team lease\b", "A TeamLease"), (r"\bHCL Tech\b", "HCLTech"), (r"\bmasterclass\b", "master class")]
# whisper mishears of this voice, fixed on the word list (they can straddle two cues): (heard tokens, script text)
TOKFIX = [(["pile", "as", "we"], "pile. Ashby"), (["as", "we"], "Ashby"), (["Now,", "Cree's"], "Naukri's"), (["Now", "Cree's"], "Naukri's"), (["Nowcree's"], "Naukri's"), (["NowCree's"], "Naukri's"), (["who", "are", "already"], "were already"),
          (["wide", "collar"], "white-collar"), (["anti-level"], "entry-level"), (["wipe."], "vibe."), (["They", "were"], "there were"),
          (["Antropic,"], "Anthropic,"), (["grade"], "grad"),
          (["HackerMuse"], "Hacker News"), (["WhoIsHiring."], "Who is hiring."), (["Since", "October,"], "This October,"), (["Vibes,"], "vibes,"),
          (["Now,", "Chris"], "Naukri's"), (["defense.", "Pays,"], "defense, space,"), (["Pays,"], "space,"), (["Infoyage,"], "Info Edge,"), (["Nokia,"], "Naukri,"), (["East"], "each"),
          (["rank"], "shrank"), (["asked", "for."], "ask for."), (["test", "it"], "tests it,"), (["grads,", "indeed"], "grads. Indeed")]


# same-length fixes where only whisper's punctuation/case drifted: (heard tokens, script tokens), timings kept
SEQFIX = [("topic in October 2018. They were 894 posts this October. They were", "topic. In October 2018, there were 894 posts. This October, there were"),
          ("sound for some doors? Yes, but I didn't want to trust a wipe. So I went and counted every month. Hacker News",
           "sound? For some doors, yes. But I didn't want to trust a vibe, so I went and counted. Every month, Hacker News"),
          ("new grads though, indeed found", "new grads, though. Indeed found"), ("we use to expect", "we used to expect"),
          ("reads a code,", "reads the code,"), ("remained steady", "remains steady"), ("Back in February though,", "Back in February, though,"),
          ("take. In four moves, based on everything we just saw, first apply", "take, in four moves, based on everything we just saw. First, apply"),
          ("knock, tell me", "knock. Tell me"), ("added this,", "added this.")]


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
CLIPS = {"lamoreaux": "[Nickle LaMoreaux, IBM] And yes, that is for software developers. And yes, it's for all these jobs that we're being told AI can do.",
         "pichai": "[Sundar Pichai, Google] We'll introduce at least one round of in-person interviews for people just to make sure the fundamentals are there."}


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
    words = json.loads((ROOT / f"assets/voice/{sid}-words.medium.en.json").read_text())
    if sum(bool(re.search(r"[.,?!]$", w["text"])) for w in words) < len(words) / 25:  # medium.en sometimes drops all punctuation
        words = json.loads((ROOT / f"assets/voice/{sid}-words.json").read_text())
    words = tokfix(words)
    for a, b, text in cues(words):
        for pat, rep in FIX:
            text = re.sub(pat, rep, text)
        items.append([a + off, b + off, text])
    shots = json.loads((ROOT / f"build/shots/{sid}.json").read_text())
    for sh in shots:
        if sh["type"] == "qc" and sh["clip"] in CLIPS:  # the subject's own words, as one or two cues over the clip
            t0, t1 = rows[sid]["start"] + sh["t"], rows[sid]["start"] + sh["end"]
            q = CLIPS[sh["clip"]]; mid = q.find(". ", len(q) // 3)
            parts = [q[: mid + 1], q[mid + 2:]] if mid > 0 else [q]
            for k, p in enumerate(parts):
                items.append([t0 + (t1 - t0) * k / len(parts), t0 + (t1 - t0) * (k + 1) / len(parts) - 0.05, p])
items.sort()
OUT.write_text("".join(f"{i}\n{ts(a)} --> {ts(min(b, items[i][0] - 0.02) if i < len(items) else b)}\n{t}\n\n" for i, (a, b, t) in enumerate(items, 1)))
print(OUT, len(items), "cues")
