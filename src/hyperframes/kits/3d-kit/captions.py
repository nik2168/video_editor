"""Caption cards from assets/voice/words.json -> index.html (between <!-- CAPTIONS --> and <!-- AUDIO -->), plus the vo <audio> after <!-- AUDIO -->.
1-2 words a card, never straddling a sentence; each card snaps to its first word. Idempotent. usage: [COLOR2=1] python3 captions.py <slug>"""
import json, os, re, sys
COLOR2 = os.environ.get("COLOR2") == "1"   # COLOR2=1: last word of each card in <b class=c0..c4> (default off = old look)
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2] / "videos" / sys.argv[1]
MAXC, MAXW = 15, 2
flat = json.loads((ROOT / "assets/voice/words.json").read_text())
takes = []
for w in flat:
    if not takes or takes[-1][0]["id"] != w["id"]: takes.append([])
    takes[-1].append(w)
cards = []
for words in takes:
    cur = []
    for w in words:
        cand = " ".join([*(x["text"].strip() for x in cur), w["text"].strip()])
        if cur and (len(cur) >= MAXW + (w["start"] - cur[0]["start"] < 0.22) or len(cand) > MAXC or re.search(r"[,.?]$", cur[-1]["text"].strip())):
            cards.append(cur); cur = []
        cur.append(w)
    if cur: cards.append(cur)
out = []
for i, c in enumerate(cards):
    text = re.sub(r"[.,?]$", "", " ".join(w["text"].strip() for w in c)).strip()
    if any(c[0] is ws[0] for ws in takes): text = text[0].upper() + text[1:]
    start, end = c[0]["start"], c[-1]["end"]
    nxt = cards[i + 1][0]["start"] if i + 1 < len(cards) else end + 0.45
    dur = round(min(max(end - start + 0.30, 0.45), nxt - start), 2)
    if COLOR2: ws = text.split(" "); text = " ".join(ws[:-1] + [f'<b class="c{i % 5}">{ws[-1]}</b>'])   # last word coloured (Yoin look)
    out.append(f'<div id="cap{i}" class="clip cap" data-start="{round(start, 2)}" data-duration="{dur}" data-track-index="2"><span>{text}</span></div>')
    print(f"{start:6.2f} +{dur:4.2f}  {text}")
f = ROOT / "index.html"; h = f.read_text()
DUR = re.search(r'id="root"[^>]*data-duration="([\d.]+)"', h)[1]
AUDIO = f'<audio id="vo" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" src="assets/voice/vo.wav"></audio>'
h = re.sub(r"<audio id=\"vo\"[^\n]*</audio>\n?", "", h)
h = re.sub(r"<!-- CAPTIONS -->.*?<!-- AUDIO -->\n?", lambda m: "<!-- CAPTIONS -->\n" + "\n".join(out) + "\n<!-- AUDIO -->\n" + AUDIO + "\n", h, flags=re.S)
f.write_text(h); print(len(out), "cards -> index.html")
