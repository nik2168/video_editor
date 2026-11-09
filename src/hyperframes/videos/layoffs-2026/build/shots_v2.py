"""v2 shot lists (2026-11-08 review): real stock only (Mixkit/Pixabay, no AI-generated), every asset <= 2 uses,
no Pikachu / skeptical-kid, no India framing, new representations (inbox card, 1-in-5 people row, offer cards,
receipt, org chart, captioned memes from build/memes.py). Writes build/shotlists/<id>.json (v1 = the scratchpad shots.py).
usage: .venv/bin/python src/hyperframes/videos/layoffs-2026/build/shots_v2.py"""
import json
import re
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/shotlists"
L = "assets/logos/"; P = "assets/img/people/"; M = "assets/img/memes/"


def tag(text, x, y, at, cls="lab", rot=-2, **k): return dict(text=text, cls=cls, x=x, y=y, rot=rot, at=at, **k)
def co(img, x, y, w, at, frm="r", **k): return dict(img=img, x=x, y=y, w=w, at=at, **{"from": frm}, **k)
def lg(img, x, y, w, at, rot=-4): return dict(img=img, x=x, y=y, w=w, rot=rot, at=at)
def gv(src, cap, dur=2.6, full=True, **k): return {"gv": dict(src=src, full=full, dur=dur, cap=cap, **k)}
def mm(img, **k):
    w, h = Image.open(ROOT / img).size
    return dict({"img": img, "ar": round(w / h, 3), "cap": False}, **k)
def IMG(f, h=70): return f'<img src="{L}{f}" style="height:{h}px;display:block">'
def people(at_list, red, y=330, x0=250, step=300, cls="box"):  # a row of 5 people, one turns red: "1 in 5"
    return [tag('<span style="font-size:120px;line-height:1">👤</span>', x0 + k * step, y, at, "box rd" if k == red else cls, 0) for k, at in enumerate(at_list)]
PUSH = [1.0, 1.12]
EMAIL = '<b style="font-size:30px;color:#666">From: HR</b><br>Subject: An update on your role'

S = {}
S["s1-cold-open"] = [
 [0, "blank", {"bv": "night-office", "push": PUSH, "tags": [tag("ONE MORNING…", 160, 160, 0, "lab xl")]}],
 ["opening your email", "blank", {"bv": "email-laptop", "push": [1.0, 1.1], "tags": [tag(EMAIL, 640, 260, "email", "bub", 0)]}],
 ["doesn't exist", "blank", {"bv": "desk-box", "push": [1.0, 1.08], "tags": [tag("ROLE: GONE", 1100, 760, "anymore", "stamp", -9)]}],
 ["This week", "ev", {"img": "ev-fortune", "w": 1500, "rot": -1.5, "hl": [{"p": "1,271 employees, or 22%", "at": "1,271"}], "src": "Fortune · <b>6 Nov 2026</b>",
   "lg": [lg(L + "canva-real.jpg", 90, 790, 300, "Canva", -6)], "co": [co(P + "perkins-1.png", 1300, 200, 640, "Canva")]}],
 ["That's more than", "blank", {"tags": [tag("22% OF CANVA", 560, 110, "more", "lab xl r", -2)] + people(["one", "one|+0.12", "one|+0.24", "one|+0.36", "five"], 4, y=330, x0=260) + [tag("≈ 1 IN 5", 700, 720, "five", "lab xl", 2)]}],
 ["And Canva is just", "blank", {"bv": "suit-walking", "push": PUSH, "tags": [tag("CANVA IS JUST THE LATEST", 140, 160, "latest", "lab xl")]}],
 ["This year", "blank", {"co": [co(P + "bezos-laugh.png", -60, 330, 620, "Amazon", "l", rot=-4), co(P + "zuck-1.png", 400, 380, 560, "Meta", "b"), co(P + "ellison-2.png", 860, 350, 600, "Oracle", "b", rot=3), co(P + "satya-1.png", 1340, 370, 620, "Microsoft", "r", rot=4)],
   "tags": [tag("THIS YEAR…", 700, 60, 0.05, "lab"), tag(IMG("amazon.svg"), 140, 190, "Amazon", "box", -4), tag(IMG("meta.svg"), 560, 210, "Meta", "box", 4), tag(IMG("oracle.svg"), 1020, 190, "Oracle", "box", -3), tag(IMG("microsoft.svg"), 1520, 200, "Microsoft", "box", 5),
            tag(IMG("ups-real.png", 150), 840, 560, "UPS", "box", -8), tag("EVEN UPS?!", 1080, 880, "UPS", "lab r", 3)]}],
 ["Layoffs.fyi has", "stat", {"v": "142,000", "y": 200, "lab": "TECH JOBS GONE · 2026", "labAt": "tech jobs", "src": "Layoffs.fyi · as of <b>5 Nov 2026</b>", "co": [co(M + "harold.png", -40, 420, 720, "gone", "l")]}],
 ["And that's only tech", "blank", gv("this-is-fine", "THE JOB MARKET IN 2026:", 2.4)],
 ["In this video", "blank", {"bv": "keyboard", "push": [1.0, 1.08], "tags": [tag("WHO'S CUTTING", 160, 200, "who's cutting", "box"), tag("WHY THEY SAY THEY'RE CUTTING", 520, 470, "why", "box rd", 1.5), tag("WHERE THE SALARY MONEY GOES 💸", 640, 740, "salary", "box gr", -1)]}],
 ["^going|+0.25", "qc", {"clip": "code-intro-dark"}],
]
S["s2-canva"] = [
 [0, "blank", {"co": [co(P + "perkins-1.png", 1020, 60, 900, 0.05)], "lg": [lg(L + "canva-real.jpg", 160, 300, 620, 0.1, -5)], "tags": [tag("MELANIE PERKINS", 170, 640, "Melanie", "lab"), tag("CO-FOUNDER & CEO, CANVA", 180, 760, "founder", "px", 0)]}],
 ["wrote that", "ev", {"img": "ev-fortune2", "w": 1500, "rot": 1, "from": "slowed this year for the first time in a decade", "to": "simplifying layers, consolidating overlapping responsibilities",
   "hl": [{"p": "slowed this year for the first time in a decade", "at": "slowed"}], "point": [{"p": "slowed this year for the first time in a decade", "at": "growth"}], "src": "Fortune · <b>6 Nov 2026</b>"}],
 ["So the plan", "blank", {"bv": "office-meeting", "push": PUSH, "tags": [tag("FEWER LAYERS", 160, 160, "layers", "lab xl"), tag("SAME JOB × 2 ❌", 980, 780, "twice", "lab r", 2)]}],
 ["What everyone on", "blank", {"bv": "phone-scroll", "push": [1.0, 1.1], "tags": [tag("LINKEDIN, THIS WEEK:", 140, 150, "LinkedIn", "lab"), tag("THE EXIT PACKAGE 👀", 520, 760, "exit package", "box", -2)]}],
 ["at least six", "blank", {"tags": [tag("CANVA'S EXIT PACKAGE", 160, 90, "six", "lab"),
   tag("6 MONTHS' PAY", 200, 280, "six", "box gr", -2), tag("1 YEAR HEALTH COVER", 560, 450, "health", "box", 1.5),
   tag("1:1 CAREER COACHING", 300, 620, "coaching", "box", -1), tag("$10,000 GRANT", 760, 800, "grant", "box gr", 2)], "src": "Fortune · <b>6 Nov 2026</b>"}],
 ["start a business", "mm", mm(M + "l26-oprah.png")],
 ["People are calling", "ev", {"img": "ev-fortunehead", "w": 1400, "rot": 1.5, "hl": [{"p": "how to handle layoffs", "at": "masterclass"}], "src": "Fortune · <b>6 Nov 2026</b>"}],
 ["which is a nice", "blank", dict(gv("sweating-peele", "OTHER HR TEAMS READING THIS:", 1.25), bv="email-laptop", push=[1.0, 1.08], tags=[tag("AN EMAIL NOBODY WANTS 📧", 220, 760, "nobody", "box rd", -2)])],
 ["And to be fair", "blank", {"bv": "skyscrapers", "push": PUSH, "tags": [tag("NOT ALL LEAVING", 150, 150, "leaving", "lab xl"), tag("SOME: NEW ROLES", 160, 620, "new roles", "box gr", -1), tag("SOME: MOVE TO SYDNEY 🇦🇺", 760, 800, "Sydney", "box", 1.5)]}],
]
RECEIPT = [("UPS*", "30,000"), ("AMAZON*", "30,000"), ("ORACLE", "21,000"), ("OMNICOM", "15,000"), ("META", "8,000"), ("MICROSOFT", "4,800"), ("DOW", "4,500")]
S["s3-the-list"] = [
 [0, "blank", gv("michael-scott-no", "MOST COMPANIES, ASKED FOR A $10K GRANT:", 2.4)],
 ["so let's look", "blank", {"bv": "empty-office", "push": PUSH, "tags": [tag("THE BIG NAMES · 2026", 160, 420, "names", "lab xl")]}],
 ["UPS said", "stat", {"v": "30,000", "y": 200, "lab": "UP TO · OPERATIONAL JOBS", "labAt": "operational", "lg": [lg(L + "ups-real.png", 120, 90, 210, "UPS", -6)]}],
 ["mostly because", "blank", {"bv": "courier-boxes", "push": PUSH, "tags": [tag("REASON: FEWER AMAZON PACKAGES 📦", 200, 760, "Amazon", "stamp", -4)]}],
 ["Amazon cut", "stat", {"v": "16,000", "y": 160, "lab": "+ 14,000 LAST OCTOBER", "labAt": "after", "lg": [lg(L + "amazon.svg", 110, 90, 260, "Amazon")], "co": [co(P + "jassy-1.png", 1320, 300, 640, "Amazon")], "tags": [tag("ANDY JASSY · CEO", 1250, 960, "corporate", "px", 0)]}],
 ["That's about", "stat", {"v": "≈ 30,000", "cls": "r", "y": 200, "lab": "IN A FEW MONTHS", "labAt": "few months", "co": [co(M + "co-futurama-fry.png", -30, 400, 640, "few months", "l")]}],
 ["Omnicom", "stat", {"v": "15,000", "y": 260, "lab": "AFTER ITS BIG MERGER", "labAt": "merger", "lg": [lg(L + "omnicom.png", 610, 90, 700, "Omnicom", -2)], "tags": [tag("MERGER", 1400, 760, "merger", "stamp", -10)]}],
 ["Meta cut", "stat", {"v": "8,000", "y": 200, "lab": "≈ 10% OF META", "labAt": "roughly", "lg": [lg(L + "meta.svg", 110, 90, 240, "Meta")], "co": [co(P + "zuck-1.png", 1340, 280, 600, "Meta")]}],
 ["Microsoft cut", "stat", {"v": "4,800", "y": 200, "lab": "MOSTLY SALES + XBOX", "labAt": "sales", "lg": [lg(L + "microsoft.svg", 110, 90, 180, "Microsoft")], "co": [co(P + "satya-1.png", 1340, 300, 600, "Microsoft")]}],
 ["Oracle's own", "stat", {"v": "−21,000", "cls": "r", "y": 200, "lab": "FEWER EMPLOYEES · FY26 FILING", "labAt": "fewer", "lg": [lg(L + "oracle.svg", 110, 90, 300, "Oracle's")], "co": [co(P + "ellison-2.png", 1480, 380, 500, "Oracle's")], "tags": [tag("FILING: AI 🤖", 300, 860, "points", "stamp", -8)]}],
 ["chemical company", "blank", {"bv": "robot-line", "push": PUSH, "lg": [lg(L + "dow.png", 140, 110, 520, "chemical", -4)], "tags": [tag("4,500 JOBS", 200, 520, "jobs", "lab xl"), tag("“AI AND AUTOMATION”", 760, 800, "automation", "stamp", -5)]}],
 ["And just in", "blank", {"bv": "office-laptop2", "push": PUSH, "lg": [lg(L + "squarespace.png", 120, 90, 380, "Squarespace", -3)],
   "tags": [tag("FISERV", 640, 200, "Fiserv", "box"), tag("BLOCK", 1020, 340, "Block", "box rd", 2), tag("ANGI", 1380, 200, "Angie", "box", -3), tag("DISNEY (REPORTEDLY)", 620, 760, "Disney", "box gr", 1)]}],
 ["So, the obvious", "blank", {"tags": [tag("THE TALLY SO FAR:", 600, 60, 0.02, "lab", 0)] +
   [tag(f"{n:<11}{v:>7}".replace(" ", "\u00a0"), 640, 200 + k * 92, round(0.15 + k * 0.22, 2), "px", 0) for k, (n, v) in enumerate(RECEIPT)] +
   [tag("≈ 113,000 · JUST 7 NAMES", 560, 870, 1.9, "box rd", -1)], "src": "*UPS: planned, up to · Amazon: since Oct 2025"}],
 ["doing this", "blank", gv("travolta-confused", "ME, LOOKING AT ALL OF THIS AT ONCE:", 3.2)],
]
ORG = {"nodes": [{"id": "ceo", "label": "CEO", "x": 960, "y": 200, "w": 260, "h": 110, "c": "org", "at": "Companies"},
                 {"id": "m1", "label": "MANAGER", "x": 520, "y": 470, "w": 300, "h": 100, "c": "pur", "at": "Companies|+0.15"},
                 {"id": "m2", "label": "MANAGER", "x": 960, "y": 470, "w": 300, "h": 100, "c": "pur", "at": "Companies|+0.25"},
                 {"id": "m3", "label": "MANAGER", "x": 1400, "y": 470, "w": 300, "h": 100, "c": "pur", "at": "Companies|+0.35"}] +
                [{"id": f"t{k}", "label": "TEAM", "x": 300 + k * 264, "y": 780, "w": 220, "h": 100, "c": "grn", "at": "Companies|+0.5"} for k in range(6)],
       "edges": [{"a": "ceo", "b": f"m{i}", "at": "Companies|+0.4"} for i in (1, 2, 3)] +
                [{"a": f"m{1 + k // 2}", "b": f"t{k}", "at": "Companies|+0.6"} for k in range(6)] +
                [{"a": "ceo", "b": f"t{k}", "at": "merging", "dash": True, "c": "grn"} for k in (0, 2, 3, 5)],
       "dim": [{"ids": ["m1", "m2", "m3", "ceo>m1", "ceo>m2", "ceo>m3"] + [f"m{1 + k // 2}>t{k}" for k in range(6)], "at": "managers"},
               {"ids": ["t1", "t4"], "at": "closing"}]}
S["s4-three-reasons"] = [
 [0, "word", {"b": "3 BIG REASONS"}],
 ["comes from", "ev", {"img": "ev-chall", "w": 1800, "rot": -1, "hl": [{"p": "With 130,531 cuts so far this year, Market/Economic Conditions has overtaken Artificial Intelligence (AI) as the leading reason", "at": "tracks"}], "src": "Challenger, Gray &amp; Christmas · <b>5 Nov 2026</b>"}],
 ["Now, you'd", "blank", {"tags": [tag("#1 REASON = A.I.?", 300, 320, "guess", "lab xl"), tag("NOPE ❌", 700, 640, "not", "stamp", -8)]}],
 ["The biggest one", "word", {"b": "1 · MONEY 💸"}],
 ["Costs are up", "blank", {"bv": "counting-money", "push": PUSH, "tags": [tag("COSTS ↑", 150, 160, "Costs", "lab xl r"), tag("GROWTH ↓", 760, 420, "growth", "lab xl"), tag("PROTECT THE MARGINS 🛡️", 300, 780, "margins", "box", -1)]}],
 ["Market and economic", "stat", {"v": "#1", "y": 140, "lab": "“MARKET + ECONOMY”", "labAt": "number one", "tags": [tag("130,531 US CUTS", 640, 820, "cuts", "lab r", 2)], "src": "Challenger, Gray &amp; Christmas · 2026 YTD", "co": [co(M + "co-sad-pablo-escobar.png", 1420, 520, 520, "number one")]}],
 ["The second is", "word", {"b": "2 · RESTRUCTURING 🏗️"}],
 ["Companies are removing", "dia", dict(ORG, tags=[tag("− MANAGERS", 120, 90, "managers", "lab r", -3), tag("TEAMS MERGED", 1180, 90, "merging", "lab g", 3)])],
 ["Amazon literally", "blank", {"co": [co(P + "jassy-2.png", 980, 160, 900, "Amazon")], "lg": [lg(L + "amazon.svg", 140, 120, 300, "Amazon")], "tags": [tag("“REDUCING LAYERS”", 150, 430, "reducing", "lab xl")]}],
 ["Canva said", "blank", {"lg": [lg(L + "canva-real.jpg", 640, 120, 640, "Canva", -4)], "tags": [tag("“SIMPLIFYING LAYERS”", 140, 600, "same", "lab xl"), tag("SAME IDEA AS AMAZON 🤝", 640, 860, "same|+0.3", "box gr", 2)]}],
 ["The idea is", "blank", {"bv": "office-laptop2", "push": PUSH, "tags": [tag("FEWER MEETINGS", 160, 160, "meetings", "box"), tag("FASTER DECISIONS", 620, 440, "faster", "box rd", 1.5), tag("SMALLER TEAMS", 1060, 720, "smaller", "box gr", -1)]}],
 ["And the third", "word", {"b": "3 · A.I. 🤖"}],
 ["This year, companies", "ev", {"img": "ev-challai", "w": 1800, "rot": 1, "hl": [{"p": "AI has been cited in 121,401 job cut announcements so far in 2026, approximately 20% of all cuts", "at": "named"}], "src": "Challenger, Gray &amp; Christmas · <b>5 Nov 2026</b>"}],
 ["That's about one", "blank", {"tags": people(["one", "one|+0.12", "one|+0.24", "one|+0.36", "five"], 4, y=330, x0=160, step=270, cls="box yw") + [tag("US JOB CUTS THAT NAME A.I.", 380, 160, "one", "lab", -1), tag("1 IN 5", 520, 720, "five", "lab xl y", 2)],
   "co": [co(M + "co-something-of-a-scientist.png", 1400, 520, 520, "see why")]}],
 ["chatbots", "blank", {"bv": "call-center", "push": PUSH, "tags": [tag("CHATBOTS → SUPPORT", 150, 160, "chatbots", "lab xl")]}],
 ["tools help", "blank", {"bv": "programmer", "push": PUSH, "tags": [tag("TOOLS → CODE", 150, 160, "developers", "lab xl")]}],
 ["systems go", "blank", {"bv": "stock-screen", "push": PUSH, "tags": [tag("DATA → MINUTES", 150, 160, "minutes", "lab xl")]}],
 ["Work that needed", "blank", {"co": [co(M + "harold.png", -40, 300, 720, "big team", "l"), co(M + "gigachad.png", 1080, 120, 820, "smaller")], "tags": [tag("THE OLD TEAM", 120, 160, "big team", "lab"), tag("1 DEV + A.I.", 1180, 960, "smaller", "lab g")]}],
 ["And it's moving", "blank", {"bv": "factory-robot", "push": PUSH, "tags": [tag("AGENTS 🤖", 150, 160, "agents", "lab xl"), tag("USE SOFTWARE", 200, 560, "software", "box"), tag("FINISH TASKS", 760, 700, "tasks", "box rd", 1.5), tag("MAKE DECISIONS", 1180, 860, "decisions", "box gr", -1)]}],
 ["Still, not every", "mm", mm(M + "l26-always.png")],
 ["Some companies are", "blank", {"bv": "bored-office", "push": PUSH, "tags": [tag("WEAK DEMAND 📉", 150, 160, "weak", "lab xl")]}],
 ["Others are cutting", "blank", {"bv": "data-center", "push": PUSH, "tags": [tag("STAFF ↓", 150, 160, "staff", "lab xl r"), tag("A.I. DATA CENTERS ↑", 700, 760, "billions", "lab xl g")]}],
 ["So in some", "mm", mm(M + "l26-boyfriend.png", tags=[tag("👈 WHERE THE SALARY MONEY WENT", 560, 960, "moved", "box yw", -1)])],
]
S["s5-india"] = [
 [0, "mm", mm(M + "l26-panik.png", w=1100)],
 ["Some of the biggest", "lgs", {"items": [{"img": L + "hcltech.png", "at": "biggest"}, {"img": L + "infosys.png", "at": "services"}, {"img": L + "tcs.png", "at": "companies"}, {"img": L + "wipro.png", "at": "world"}], "tags": [tag("LATEST RESULTS 📊", 600, 820, "added", "lab", 1)]}],
 ["HCL Tech added", "bars", {"items": [{"h": 420, "v": "+6,450", "lab": "HCLTECH", "c": "#2BB673", "at": "added"}, {"h": 292, "v": "+4,480", "lab": "INFOSYS", "c": "#2BB673", "at": "Infosys"}, {"h": 277, "v": "+4,258", "lab": "TCS", "c": "#2BB673", "at": "TCS"}, {"h": 437, "v": "−6,716", "lab": "WIPRO", "c": "#EC213F", "at": "Wipro"}], "src": "Jul–Sep 2026 headcount · company results"}],
 ["So the cuts", "blank", dict(gv("blinking-guy", "WAIT, SO WHO'S GETTING THE EMAIL?", 2.4), bv="walk-away", push=PUSH, tags=[tag("NOT EVERYWHERE…", 160, 160, "landing", "lab xl"), tag("VERY SPECIFIC PLACES 📍", 220, 760, "specific", "box rd", -1)])],
 ["Oracle started", "blank", {"co": [co(P + "ellison-1.png", 1300, 40, 420, "Oracle")], "lg": [lg(L + "oracle.svg", 160, 70, 300, "Oracle"), lg(L + "microsoft.svg", 160, 560, 170, "Microsoft", 4)],
   "tags": [tag("NEW ROUND · SEPTEMBER", 160, 330, "September", "lab"), tag("EXIT PACKAGES 🚪", 380, 590, "exit", "lab r"), tag("VOLUNTARY EXITS", 380, 800, "leave", "box", -1)]}],
 ["And in late", "ev", {"img": "ev-innodata", "w": 1500, "rot": 1, "hl": [{"p": "nearly 550 employees", "at": "let"}], "src": "People Matters · <b>27 Oct 2026</b>", "tags": [tag("REPORTED", 1380, 760, "reportedly", "stamp", -8)]}],
 ["The ironic", "mm", mm(M + "l26-pigeon.png", w=1000)],
 ["And then there's", "blank", {"bv": "dark-office", "push": PUSH, "tags": [tag("“SILENT LAYOFFS”", 150, 160, "silent", "lab xl"), tag("NO ANNOUNCEMENT", 200, 420, "announcement", "box"), tag("BAD REVIEW", 260, 560, "review", "box rd", 1), tag("ROLE RESTRUCTURED", 320, 700, "restructured", "box", -1), tag("👉 THE DOOR 🚪", 380, 840, "door", "box gr", 1)],
   "co": [co(M + "monkey.png", 1440, 600, 460, "nudge")]}],
]
SHEET = '<div style="font:700 52px/1.8 \'Pixelify Sans\',monospace;white-space:pre">EMPLOYEE   ROLE        STATUS\n#4,181     ANALYST     ACTIVE\n<span style="background:#EC213F;color:#fff">#4,182     DEVELOPER   AFFECTED</span>\n#4,183     DESIGNER    ACTIVE</div>'
S["s6-human"] = [
 [0, "blank", {"tags": [tag("TO A COMPANY:", 180, 110, 0.05, "lab"), tag(SHEET, 180, 300, "line", "box", 0)]}],
 ["It can mean", "blank", {"bv": "stock-screen", "push": PUSH, "tags": [tag("MARGINS ↑", 160, 200, "margins", "lab xl g"), tag("INVESTORS 😊", 900, 700, "investors", "lab xl")]}],
 ["But for the", "blank", {"bv": "discouraged", "push": PUSH, "tags": [tag("THE PERSON WHO GETS THE EMAIL", 150, 820, "person", "lab")]}],
 ["It means the", "blank", {"bv": "desk-box", "push": [1.0, 1.06], "tags": [tag("NEXT SALARY", 160, 140, "salary", "lab xl"), tag("RENT + LOANS", 260, 360, "rent", "lab xl"), tag("SCHOOL FEES", 360, 580, "school", "lab xl"), tag("HOW LONG?", 460, 800, "how long", "lab xl r")]}],
 ["And most people", "mm", mm(M + "l26-pawn.png")],
 ["Even if you", "blank", {"bv": "overtime", "push": PUSH, "tags": [tag("LEARN FASTER", 160, 180, "learn", "lab xl"), tag("DO MORE", 300, 420, "more", "lab xl"), tag("FEWER PEOPLE AROUND", 440, 760, "fewer", "lab r")]}],
 ["AI will create", "blank", {"bv": "crowd-junction", "push": PUSH, "tags": [tag("NEW JOBS ✨", 160, 160, "new jobs", "lab xl g"), tag("…NOT IN THE SAME PLACES", 300, 760, "cities", "lab r"), tag("…NOT FOR THE SAME PEOPLE", 300, 880, "people", "lab r")]}],
]
S["s7-close"] = [
 [0, "blank", {"bv": "night-office", "push": PUSH, "tags": [tag(EMAIL, 1100, 200, 0.1, "bub", 0), tag("HOW MANY JOBS CAN A.I. REPLACE?", 150, 820, "replace", "lab")]}],
 ["As AI starts", "blank", {"bv": "robot-line", "push": PUSH, "tags": [tag("TOO FAST?", 160, 420, "fast", "lab xl r")]}],
 ["And will we", "blank", {"bv": "data-center", "push": PUSH, "tags": [tag("STILL IN CONTROL?", 160, 420, "control", "lab xl")]}],
 ["Let me know", "blank", {"bv": "keyboard", "push": [1.0, 1.06], "tags": [tag("HAS YOUR COMPANY CUT JOBS THIS YEAR? 👇", 200, 440, "comments", "box", -1)]}],
 ["So that's what", "blank", {"bv": "commuters", "push": PUSH}],
 ["^next one|+0.4", "end", {"p": "👇 Sources & data in the description"}],
]

# asset rules live in the story kit (kits/story/rules.py): <= 2 uses, no banned memes, real b-roll only
import sys
sys.path.insert(0, str(ROOT.parents[1] / "kits/story"))
from rules import check
use = check(S, ROOT, extra_banned=(r"india", "🇮🇳", r"\bemi\b"))  # this video: no India framing (user 2026-11-08)

for k, v in S.items():
    (OUT / f"{k}.json").write_text("[\n" + ",\n".join(" " + json.dumps(x, ensure_ascii=False) for x in v) + "\n]\n")
print("ok", {k: len(v) for k, v in S.items()})
print("uses:", dict(sorted(use.items(), key=lambda x: -x[1])))
