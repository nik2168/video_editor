"""LONG copy of build/captions.py: caption cards from assets/voice-long/words.json (max 4 words / 22 chars per card, never
straddling a sentence), Sun / Earth / Moon capitalised, written between the <!--CAPS--> markers of long/index.html.
Also sets every data-duration of 287.94 in long/index.html to the real timeline end from assets/voice-long/beats.json.
usage: python3 build/captions-long.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "long/index.html"
MAXC = 22          # 22 chars a card
MAXW = 4           # 4 words a card
MINC = 0
PLACE = {"sun": "Sun", "earth": "Earth", "moon": "Moon"}

flat = json.loads((ROOT / "assets/voice-long/words.json").read_text())   # [{id, text, start, end}]
beats = json.loads((ROOT / "assets/voice-long/beats.json").read_text())
END = beats["end"]

takes = []
for w in flat:
    if not takes or takes[-1][0]["id"] != w["id"]: takes.append([])
    takes[-1].append(w)

cards = []
for words in takes:
    cur = []
    for w in words:
        txt = w["text"].strip()
        cand = " ".join([*(x["text"].strip() for x in cur), txt])
        # break before a word that would overflow, and prefer breaking after punctuation
        if cur and (len(cur) >= MAXW or len(cand) > MAXC or (re.search(r"[,.?]$", cur[-1]["text"].strip()) and len(cand) > MINC)):
            cards.append(cur); cur = []
        cur.append(w)
    if cur:
        cards.append(cur)

out = []
for i, c in enumerate(cards):
    text = " ".join(w["text"].strip() for w in c).strip()
    text = re.sub(r"[.,?]$", "", text)
    text = re.sub(r"\b(sun|earth|moon)\b", lambda m: PLACE[m.group(1).lower()], text, flags=re.I)
    if any(c[0] is tk[0] for tk in takes): text = text[0].upper() + text[1:]   # a take starts a sentence
    start = c[0]["start"]
    end = c[-1]["end"]
    nxt = cards[i + 1][0]["start"] if i + 1 < len(cards) else end + 0.45
    dur = round(min(max(end - start + 0.30, 0.45), nxt - start), 2)
    out.append(f'<div id="cap{i}" class="clip cap" data-start="{round(start, 2)}" data-duration="{dur}" data-track-index="2"><span>{text}</span></div>')
    print(f'{start:6.2f} +{dur:4.2f}  {len(text):2d}  {text}')

page = PAGE.read_text()
block = "<!--CAPS-->\n" + "\n".join(out) + "\n<!--/CAPS-->"
if "<!--CAPS-->" in page:
    page = re.sub(r"<!--CAPS-->.*?<!--/CAPS-->", lambda m: block, page, flags=re.S)
else:
    anchor = '<audio id="vo"'
    assert page.count(anchor) == 1, "audio anchor not found once"
    page = page.replace(anchor, block + "\n" + anchor)
page, n_dur = re.subn(r'(id="root"[^>]*data-duration=")[0-9.]+', lambda m: m.group(1) + f"{END:.2f}", page)
page, n2 = re.subn(r'(id="vo"[^>]*data-duration=")[0-9.]+', lambda m: m.group(1) + f"{END:.2f}", page)
page, n3 = re.subn(r'(duration: )[0-9.]+(?= \}\))', lambda m: m.group(1) + f"{END:.2f}", page)
assert n_dur == 1 and n2 == 1 and n3 == 1, (n_dur, n2, n3)
n_dur = n_dur + n2 + n3
PAGE.write_text(page)
print(f"\n{len(out)} cards; {n_dur} duration(s) 287.94 -> {END:.2f} in {PAGE}")
