"""Caption cards from assets/voice/words.json -> the <div class="cap"> block for index.html.
Groups words into <=MAXC-char cards that never straddle a sentence, and snaps each card to its
first word's start. usage: python3 build/captions.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAXC = 23          # .cap span is 820 px of 64 px Inter 800 and must not wrap
MINC = 10          # do not emit a lonely one-word card if it can join its neighbour
# whisper medium.en mishears a couple of unstressed function words; the script is the truth
FIX = {"The sword would": "A sword would"}

takes = json.loads((ROOT / "assets/voice/words.json").read_text())
cards = []
for words in takes:
    cur = []
    for w in words:
        txt = w["text"].strip()
        cand = " ".join([*(x["text"].strip() for x in cur), txt])
        # break before a word that would overflow, and prefer breaking after punctuation
        if cur and (len(cand) > MAXC or (re.search(r"[,.]$", cur[-1]["text"].strip()) and len(cand) > MINC)):
            cards.append(cur); cur = []
        cur.append(w)
    if cur:
        cards.append(cur)

out = []
for i, c in enumerate(cards):
    text = " ".join(w["text"].strip() for w in c).strip()
    text = re.sub(r"[.,]$", "", text)
    for a, b in FIX.items():
        text = text.replace(a, b)
    start = c[0]["start"]
    end = c[-1]["end"]
    nxt = cards[i + 1][0]["start"] if i + 1 < len(cards) else end + 0.45
    dur = round(min(max(end - start + 0.30, 0.45), nxt - start), 2)
    out.append(f'<div id="cap{i}" class="clip cap" data-start="{round(start, 2)}" data-duration="{dur}" data-track-index="2"><span>{text}</span></div>')
    print(f'{start:6.2f} +{dur:4.2f}  {len(text):2d}  {text}')
(ROOT / "build/captions.html").write_text("\n".join(out) + "\n")
print(f"\n{len(out)} cards -> build/captions.html")
