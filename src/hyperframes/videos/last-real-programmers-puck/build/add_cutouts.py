"""One-off pass (2026-10-29, user: 'use those image cutouts as much as possible'): add person + meme cutouts to every section.
Each entry: (section, cue of the row, list of co dicts, optional dict of other option changes)."""
import json
P, M = "assets/img/people/", "assets/img/memes/"
def co(img, x, y, w, at, frm="r", **k): return dict(img=img, x=x, y=y, w=w, at=at, **{"from": frm}, **k)
ADD = [
 ("s1-cold-open", "SpaceX jumped", [co(P+"elon-2.png", 1240, 250, 720, "SpaceX")]),
 ("s1-cold-open", "Meta created", [co(P+"zuck-1.png", 1300, 330, 640, "Meta")]),
 ("s1-cold-open", "Microsoft offered", [co(P+"satya-1.png", 1380, 380, 560, "Microsoft")], {"tagmove": {"≈ 1 IN 4": (760, 840)}}),
 ("s1-cold-open", "Elon Musk said", [co(P+"elon-3.png", 1300, 290, 680, "Elon")], {"lg": []}),
 ("s1-cold-open", "the poster child", [co(M+"pablo.png", 1500, 560, 380, "lost")]),
 ("s1-cold-open", "And last week", [co(P+"jensen-1.png", -60, 260, 620, "last week", "l", rot=-6),
                                    co(P+"jensen-4.png", 1320, 300, 600, "boss", "r", rot=5),
                                    co(P+"jensen-3.png", 1480, -60, 440, "Nvidia", "r", rot=180),
                                    co(P+"jensen-2.png", 620, 380, 700, "said", "b")],
   {"type": "blank", "drop": ["b"], "tags": [{"text": "NVIDIA'S CEO:", "cls": "lab", "x": 640, "y": 90, "rot": -2, "at": "boss"}]}),
 ("s1-cold-open", "And on Monday", [co(P+"dario-1.png", 1360, 330, 600, "Anthropic")]),
 ("s1-cold-open", "lost over", [co(M+"fry.png", 40, 520, 420, "billion", "l")]),
 ("s1-cold-open", "Let's figure", [co(M+"rollsafe.png", 1460, 540, 460, "money machine")]),
 ("s2-the-money-loop", "how one", [co(P+"jensen-3.png", 1300, 320, 640, "paid for")]),
 ("s2-the-money-loop", "Say you run", [co(P+"jensen-4.png", -80, 520, 420, "So Nvidia invests", "l", out="usually love")], {"comeme": "co-third-world-skeptical-kid.png"}),
 ("s2-the-money-loop", "that promise is", [co(P+"jensen-2.png", 1400, 380, 560, "promise")]),
 ("s2-the-money-loop", "So Nvidia's money", [co(M+"gigachad.png", 40, 600, 520, "amazing", "b")], {"tagmove": {"NVIDIA SALES ↑": (640, 110)}}),
 ("s2-the-money-loop", "It's a bit like", [co(M+"co-laughing-leo.png", 1480, 560, 420, "looks busy")]),
 ("s2-the-money-loop", "And it isn't just", [co(P+"jensen-1.png", 1460, 560, 440, "versions", "b")]),
 ("s2-the-money-loop", "also loses value", [co(M+"harold.png", 1340, 560, 560, "faster one")]),
 ("s2-the-money-loop", "So this loop", [co(M+"rollsafe.png", 1440, 520, 460, "three things")]),
 ("s2-the-money-loop", "And three weeks", [co(M+"fry.png", -40, 380, 380, "third one", "l")], {"tagmove": {"3 · LENDERS?": (560, 100)}}),
 ("s3-the-crack", "To buy all", [co(M+"harold.png", 1340, 560, 560, "debt")]),
 ("s3-the-crack", "Then in", [co(M+"monkey.png", 1500, 560, 400, "15%")]),
 ("s3-the-crack", "when a chart", [co(P+"elon-1.png", 1280, 260, 700, "Elon")], {"lg": [], "gvmove": (100, 560, 560)}),
 ("s3-the-crack", "he said lenders", [co(P+"elon-2.png", 1320, 330, 640, "lenders")], {"lg": []}),
 ("s3-the-crack", "And he said", [co(P+"elon-3.png", -60, 400, 560, "guppy-level", "l")]),
 ("s3-the-crack", "If you are wondering", [co(M+"fry.png", 1520, 600, 360, 0.05)]),
 ("s3-the-crack", "And in that same", [co(P+"elon-1.png", 640, 420, 620, "SpaceX", "b"), co(M+"monkey.png", 1400, 560, 480, "backup plan")], {"dropco": "monkey-puppet.jpg", "tagmove": {"ROCKETS + INTERNET": (60, 830)}}),
 ("s3-the-crack", "most startups", [co(M+"rollsafe.png", 1300, 420, 560, 0.1)]),
 ("s4-the-filing", 0, [co(P+"dario-1.png", 1360, 320, 600, "Anthropic")]),
 ("s4-the-filing", "reports say", [co(M+"gigachad.png", 1420, 480, 480, "trillion")]),
 ("s4-the-filing", "Three of the companies", [co(P+"satya-1.png", -40, 500, 420, "Microsoft", "l")]),
 ("s4-the-filing", "billion its spending", [co(M+"co-sad-pablo-escobar.png", 1480, 540, 420, "2045")]),
 ("s4-the-filing", "That's more than half", [co(M+"co-something-of-a-scientist.png", 1360, 520, 560, "countries")]),
 ("s4-the-filing", "Most of it", [co(M+"rollsafe.png", -40, 560, 440, "accounting", "l")]),
 ("s4-the-filing", "The filing also", [co(M+"monkey.png", 1500, 560, 400, "strange")]),
 ("s5-the-risk-factors", 0, [co(M+"co-surprised-pikachu.png", 1300, 640, 600, "34 hours")]),
 ("s5-the-risk-factors", "In July", [co(M+"co-laughing-leo.png", 1460, 540, 440, "Luckily")], {"tagmove": {"FLAGGED AS SPAM": (560, 820)}}),
 ("s5-the-risk-factors", "The filing also repeats", [], {"gv": {"src": "hackerman", "w": 560, "x": 1300, "y": 580, "rot": 3, "at": "Claude code", "dur": 2.4}}),
 ("s5-the-risk-factors", "And in June", [co(P+"dario-1.png", 1380, 380, 560, "forced")], {"tagmove": {"≈ 18 DAYS OFF": (600, 820)}}),
 ("s5-the-risk-factors", "Their founder's letter", [co(P+"dario-1.png", -40, 400, 520, "letter", "l")]),
 ("s6-is-it-popping", "But on the same", [co(P+"altman-2.png", 1320, 340, 620, "OpenAI")], {"lg": []}),
 ("s6-is-it-popping", "Experts haven't", [co(M+"fry.png", -20, 420, 400, "confirmed", "l")]),
 ("s6-is-it-popping", "About six hours", [co(P+"dario-1.png", 1380, 360, 560, "Anthropic")], {"lg": []}),
 ("s7-what-it-means-for-you", "Every one of these", [co(P+"altman-2.png", 40, 560, 420, "paying", "b"), co(P+"dario-1.png", 1460, 560, 420, "paying", "b")], {"tagmove": {"THEY'RE PAYING FOR IT": (560, 820)}}),
 ("s7-what-it-means-for-you", "Your next home", [co(M+"rollsafe.png", 1440, 520, 460, "home lab")]),
 ("s7-what-it-means-for-you", "Second", [co(M+"harold.png", 1340, 560, 560, "Somebody")]),
 ("s7-what-it-means-for-you", "Third", [co(M+"co-sad-pablo-escobar.png", 1500, 520, 380, "shuts down")]),
 ("s8-close", "Tell me", [co(M+"fry.png", 1500, 520, 380, "pop or")]),
]
for sec, cue, cos, *rest in ADD:
    o_ = rest[0] if rest else {}
    p = f"build/shotlists/{sec}.json"; rows = json.load(open(p))
    row = next(r for r in rows if r[0] == cue)
    o = row[2]
    if "type" in o_: row[1] = o_["type"]
    for k in o_.get("drop", []): o.pop(k, None)
    if "tags" in o_: o["tags"] = o_["tags"]
    if "lg" in o_: o["lg"] = o_["lg"]
    if "gv" in o_: o["gv"] = o_["gv"]
    if "gvmove" in o_: o["gv"].update(dict(zip(("x", "y", "w"), o_["gvmove"])))
    for t in o.get("tags", []):
        if t["text"] in o_.get("tagmove", {}): t["x"], t["y"] = o_["tagmove"][t["text"]]
    if "comeme" in o_:
        for c in o.get("co", []): c["img"] = M + o_["comeme"]; c["w"] = 300
    if "dropco" in o_: o["co"] = [c for c in o.get("co", []) if o_["dropco"] not in c["img"]]
    o["co"] = o.get("co", []) + cos
    json.dump(rows, open(p, "w"), ensure_ascii=False, indent=0)
    open(p, "w").write(json.dumps(rows, ensure_ascii=False, indent=0).replace("\n[", "\n ["))
print("ok", len(ADD))
