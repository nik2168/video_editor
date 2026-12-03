"""Caption cards from assets/voice/words.json -> the <div class="cap"> block for index.html.
Groups words into <=MAXC-char cards that never straddle a sentence, and snaps each card to its
first word's start. usage: python3 build/captions.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAXC = 15          # one or two words a card, like the reference
MAXW = 2
MINC = 0
# whisper medium.en mishears a couple of unstressed function words; the script is the truth
FIX = {}

flat = json.loads((ROOT / "assets/voice/words.json").read_text())   # [{id, text, start, end}] -> one list per line
takes = []
for w in flat:
    if not takes or takes[-1][0]["id"] != w["id"]: takes.append([])
    takes[-1].append(w)
def kmh(ws):   # "330 kilometers an hour" -> "330 km/h" (one caption word spanning the three)
    out, i = [], 0
    while i < len(ws):
        t = [w["text"].strip().lower().strip(".,") for w in ws[i:i + 3]]
        if len(t) == 3 and t[0] in ("km", "kilometers", "kilometres") and t[1] == "an" and t[2] == "hour":
            out.append({"text": "km/h" + ("." if ws[i + 2]["text"].strip().endswith(".") else ""), "start": ws[i]["start"], "end": ws[i + 2]["end"]}); i += 3
        else:
            out.append(ws[i]); i += 1
    return out
cards = []
for words in takes:
    cur = []
    for w in words:
        txt = w["text"].strip()
        cand = " ".join([*(x["text"].strip() for x in cur), txt])
        # break before a word that would overflow, and prefer breaking after punctuation
        if cur and (len(cur) >= MAXW + (w["start"] - cur[0]["start"] < 0.22) or len(cand) > MAXC or (re.search(r"[,.?]$", cur[-1]["text"].strip()) and len(cand) > MINC)):
            cards.append(cur); cur = []
        cur.append(w)
    if cur:
        cards.append(cur)

out = []
for i, c in enumerate(cards):
    text = " ".join(w["text"].strip() for w in c).strip()
    text = re.sub(r"[.,?]$", "", text)
    for a, b in FIX.items():
        text = text.replace(a, b)
    if any(c[0] is ws[0] for ws in takes): text = text[0].upper() + text[1:]   # a take starts a sentence
    start = c[0]["start"]
    end = c[-1]["end"]
    nxt = cards[i + 1][0]["start"] if i + 1 < len(cards) else end + 0.45
    dur = round(min(max(end - start + 0.30, 0.45), nxt - start), 2)
    out.append(f'<div id="cap{i}" class="clip cap" data-start="{round(start, 2)}" data-duration="{dur}" data-track-index="2"><span>{text}</span></div>')
    print(f'{start:6.2f} +{dur:4.2f}  {len(text):2d}  {text}')
(ROOT / "build/captions.html").write_text("\n".join(out) + "\n")
print(f"\n{len(out)} cards -> build/captions.html")
