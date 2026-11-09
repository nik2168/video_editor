"""CC track for YouTube: output/<slug>/<slug>.en.srt from the medium.en words of every section (+ each section's start
offset in sections.timeline.json) and the quote clips' own words. Known whisper mishears are fixed to the script spelling.
usage: python3 build/srt.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = ROOT.name
OUT = ROOT.parents[3] / f"output/{SLUG}/{SLUG}.en.srt"
FIX = [(r"\bLowable\b", "Lovable"), (r"\bAndrei Karpathi\b", "Andrej Karpathy"), (r"\bKarpathi\b", "Karpathy"), (r"\bMeter\b", "METR"),
       (r"\bTide Lift survey\b", "Tidelift's survey"), (r"\blead code\b", "LeetCode"), (r"\bColin's\b", "Collins"), (r"\bClowed code\b", "Claude Code"),
       (r"\bcode XCLI\b", "Codex CLI"), (r"\bSaster\b", "SaaStr"), (r"\bLama 4\b", "Llama 4"), (r"\bCurl\b", "curl"), (r"\bteste\b", "tested"),
       (r"\bSignalfire\b", "SignalFire"), (r"\bGPT 4\b", "GPT-4"), (r"\bNew York Feds\b", "New York Fed's"), (r"\bAIUs\b", "AI use"),
       # Russell (Phonon) mishears
       (r"\bP(ee|\.) ?Chai\b", "Pichai"), (r"\bAndrew Carpathy\b", "Andrej Karpathy"), (r"\bCarpathy\b", "Karpathy"), (r"\bleak code\b", "LeetCode"),
       (r"\bMater\b", "METR"), (r"(?i)\bSaste\b", "SaaStr"), (r"\bDevon\b", "Devin"), (r"\bA, I\b", "AI"), (r"\bCo pilot\b", "Copilot"),
       (r"\bCopilla\b", "Copilot"),
       # Puck (Kokoro) mishears + words whisper drops on the full section (the takes say them)
       (r"\bPitchai\b", "Pichai"), (r"(?i)\bAndre(\s+\S*\s+)?Carr ?pathy\b", "Andrej Karpathy"), (r"(?i)\bCarr ?Pathy\b", "Karpathy"), (r"\bby Andre$", "by Andrej"), (r"(?i)\bSaw ster\b", "SaaStr"), (r"\bMeter\b", "METR"),
       (r"\byou slow thinking\b", "you slowly stop thinking"), (r"\bThanks, and I'll\b", "Thanks for watching, and I'll"),
       (r"\$10,000 for real bug\b", "$100,000 for real bugs"), (r"\bSten burg\b", "Stenberg"), (r"\bSignal Fire\b", "SignalFire"), (r"\bNew York Feds\b", "New York Fed's"),
       # Puck v3 (speed 1.12) mishears; each checked against the part audio (2026-11-03)
       (r"\bwere 2% faster\b", "were 20% faster"), (r"\bIt's the old habit\b", "It's the oldest habit"), (r"\bresearcher scanners built\b", "researcher scanned apps built"),
       (r"\bLlama for launch\b", "Llama 4 launch"), (r"\bteste\b", "tested"), (r"\bat the end, approved\b", "at the end: approved"), (r"\bCo-pilot\b", "Copilot"), (r"\bco-pilot\b", "Copilot"), (r"\bAndrew Karpathy\b", "Andrej Karpathy"), (r"\bscanners\b", "scanned apps"), (r"\bby Andrew$", "by Andrej")]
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
CLIPS = {"amodei": "[Dario Amodei, Anthropic] I think we'll be there in three to six months, where AI is writing 90% of the code."}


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
            q = CLIPS[sh["clip"]]; mid = q.find(". ", len(q) // 3)
            parts = [q[: mid + 1], q[mid + 2:]] if mid > 0 else [q]
            for k, p in enumerate(parts):
                items.append([t0 + (t1 - t0) * k / len(parts), t0 + (t1 - t0) * (k + 1) / len(parts) - 0.05, p])
items.sort()
OUT.write_text("".join(f"{i}\n{ts(a)} --> {ts(min(b, items[i][0] - 0.02) if i < len(items) else b)}\n{t}\n\n" for i, (a, b, t) in enumerate(items, 1)))
print(OUT, len(items), "cues")
