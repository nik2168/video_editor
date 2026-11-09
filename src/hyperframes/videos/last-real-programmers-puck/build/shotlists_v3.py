"""v3 shot lists (2026-11-03 retention review): famous-meme type faces, a meme / cutout / fresh stock every 5-10 s, no meme reused,
crops instead of static paragraphs, lower thirds above the source pill, METR moved to the Tab Presser, end-screen-ready ending.
Writes build/shotlists/<id>.json (the v2 lists are in build/_pre-review-2026-11-03/shotlists).
usage: .venv/bin/python src/hyperframes/videos/last-real-programmers-puck/build/shotlists_v3.py"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MM = "assets/img/memes/"
FACES = ["m-bird", "m-rollsafe", "m-gru", "m-boyfriend", "m-harold", "m-pablo", "torvalds"]


def ar(img):
    w, h = Image.open(ROOT / img).size
    return round(w / h, 3)


def mm(img, **kw):  # one big meme card for the whole shot
    return dict({"img": img, "ar": ar(img), "cap": False}, **kw)


def lab(text, x, y, at, cls="lab", rot=-2, **kw):
    return dict({"text": text, "cls": cls, "x": x, "y": y, "rot": rot, "at": at}, **kw)


def faces(y=520, w=230, x0=50, step=265, at0=0.1, numbers=False):
    bh = [{"rig": r, "x": x0 + k * step, "y": y, "w": w, "at": round(at0 + k * 0.12, 2), "from": "b", "boing": 6} for k, r in enumerate(FACES)]
    tags = [lab(str(k + 1), x0 + k * step + 85, y + 400, round(at0 + 0.1 + k * 0.12, 2), cls="ntag", rot=0) for k in range(7)] if numbers else []
    return bh, tags


AGENTS = ('<div style="display:grid;grid-template-columns:560px 560px;gap:22px;font-size:30px;line-height:1.5;white-space:pre">'
          + "".join(f'<div style="background:#151515;border:1px solid #333;border-radius:14px;padding:20px 24px"><span class=c>{a}</span>\n{b}\n{c}</div>' for a, b, c in [
              ("agent 1 · refactor auth", "<span class=s>✓ 14 files changed</span>", "→ waiting for review"),
              ("agent 2 · write tests", "<span class=s>✓ 38 tests added</span>", "→ waiting for review"),
              ("agent 3 · fix flaky CI", "… running", "→ 3 retries so far"),
              ("agent 4 · migrate db", "<span class=r>⚠ needs prod access</span>", "→ waiting for review")])
          + "</div>")

S = {}

face_bh, _ = faces()
S["s1-cold-open"] = [
    [0, "stat", {"v": "75%", "cls": "r", "y": 150, "at": 0.05, "lab": "OF NEW CODE AT GOOGLE", "labAt": 0.45,
                 "bh": [{"rig": "pichai", "x": 1480, "y": 560, "w": 380, "at": 0.1, "from": "r", "bob": [{"at": "Sundar", "a": 6}]}],
                 "tags": [lab("WRITTEN BY AI", 640, 740, 0.7, cls="stamp", rot=-7)]}],
    ["said", "ev", {"img": "ev-google75", "x": 70, "w": 1120, "rot": -1.2, "hl": [{"p": "75% of all new code at Google is now AI-generated", "at": "75%"}],
                    "src": "Google · Cloud Next '26 · <b>22 Apr 2026</b>", "lg": [{"img": "assets/logos/google.svg", "x": 90, "y": 70, "w": 150, "rot": -6, "at": 0.1}],
                    "bh": [{"rig": "pichai", "x": 1260, "y": 300, "w": 540, "at": 0.05, "bob": [{"at": "75%", "a": 9}]}],
                    "tags": [lab("SUNDAR PICHAI", 110, 640, 0.1, cls="ntag", rot=0)], "push": [1.0, 1.07]}],
    ["Just last fall", "blank", {"tags": [lab("LAST FALL: 50%", 180, 300, "50%"), lab("NOW: 75%", 180, 470, "50%|+0.4", cls="lab r xl")], "push": [1.0, 1.06], "glitch": True,
                                 "gv": {"src": "thanos-inevitable", "x": 1080, "y": 300, "w": 720, "at": 0.05, "dur": 2.3, "rot": 3, "cap": "AI CODE AT GOOGLE:"}}],
    ["And Google isn't", "mm", mm(MM + "lrp-x-x-everywhere.png")],
    ["In this year's", "ev", {"img": "ev-so66", "x": 80, "w": 1180, "rot": 1, "hl": [{"p": "(66%)", "at": "two out of three"}], "src": "Stack Overflow Developer Survey · <b>Oct 2026</b>",
                              "bh": [{"rig": "ballmer", "x": 1320, "y": 330, "w": 520, "at": "developers", "boing": 12, "bob": [{"at": "coding", "a": 10}, {"at": "agent", "a": 10}]}],
                              "tags": [lab("DEVELOPERS!", 1250, 170, "developers", cls="lab r", rot=-4)]}],
    ["and Google's own", "blank", {"em": True, "bh": [{"rig": "pichai", "x": 40, "y": 360, "w": 480, "at": 0.1, "from": "l", "flip": True, "bob": [{"at": "90%", "a": 8}]}],
                                   "src": "DORA 2025 (Google) · Stack Overflow 2026"}],
    ["And that leaves", "blank", {"em": True}],
    ["Some people call", "blank", {"bh": [{"rig": "torvalds", "x": 40, "y": 360, "w": 520, "at": 0.05, "from": "l", "bob": [{"at": "last", "a": 8}]},
                                          {"rig": "carmack", "x": 700, "y": 400, "w": 520, "at": "people", "from": "b", "bob": [{"at": "real", "a": 8}]},
                                          {"rig": "stallman", "x": 1360, "y": 360, "w": 520, "at": "call", "from": "r", "bob": [{"at": "programmers", "a": 10}]}],
                                   "tags": [lab("THE LAST REAL PROGRAMMERS", 260, 110, "last real"), lab("TORVALDS", 150, 960, 0.2, cls="ntag", rot=0),
                                            lab("CARMACK", 830, 960, "people", cls="ntag", rot=0), lab("STALLMAN", 1480, 960, "call", cls="ntag", rot=0)]}],
    ["There are now", "blank", {"em": True}],
    ["Let's see", "blank", {"bh": face_bh, "tags": [lab("WHICH ONE ARE YOU?", 420, 150, "which", cls="lab xl")]}],
    ["really disappearing", "blank", {"gv": {"src": "coffin-dance", "full": True, "dur": 2.15, "cap": "WRITING CODE BY HAND?"}}],
]

S["s2-the-asteroid"] = [
    [0, "blank", {"em": True, "tags": [lab("5 YEARS, STEP BY STEP", 140, 120, 0.2)]}],
    ["Copilot", "ev", {"img": "ev-copilot", "w": 1150, "x": 110, "rot": -1, "hl": [{"p": "launching a technical preview of GitHub Copilot", "at": 0.2}],
                       "src": "GitHub blog · <b>29 Jun 2021</b>", "lg": [{"img": "assets/logos/github.svg", "x": 1450, "y": 120, "w": 220, "rot": 6, "at": 0.1}]}],
    ["It was an", "blank", {"em": True}],
    ["Then in November", "ev", {"img": "ev-altman", "x": 120, "w": 980, "rot": -1, "hl": [{"p": "today we launched ChatGPT", "at": "today"}], "src": "@sama on X · <b>30 Nov 2022</b>", "push": [1.0, 1.08],
                                "bh": [{"rig": "altman", "x": 1250, "y": 300, "w": 560, "at": "Altman", "bob": [{"at": "tweet", "a": 8}, {"at": "today", "a": 6}]}],
                                "tags": [lab("SAM ALTMAN", 1330, 870, "Altman", cls="ntag", rot=0)]}],
    ["A lot of developers", "blank", {"gv": {"src": "jonah-jameson-laughing", "full": True, "dur": 2.6, "cap": "DEVS READING AI CODE IN 2022:"}, "bv": "code-screen"}],
    ["Four months later", "ev", {"img": "ev-gpt4", "x": 120, "w": 980, "rot": 1, "hl": [{"p": "GPT-4", "at": "came out"}], "src": "@OpenAI on X · <b>14 Mar 2023</b>",
                                 "bh": [{"rig": "altman", "x": 1250, "y": 320, "w": 560, "at": 0.1, "boing": 10}]}],
    ["big step", "blank", {"gv": {"src": "mind-blown", "full": True, "dur": 1.15, "cap": "DEVS TRYING GPT-4:"}}],
    ["In March", "blank", {"tags": [lab("\"THE FIRST AI SOFTWARE ENGINEER\"", 120, 420, "first")], "push": [1.0, 1.08],
                           "gv": {"src": "fellow-kids-buscemi", "full": True, "at": "showed", "dur": 1.68, "cap": "DEVIN JOINING THE TEAM:"}, "bv": "pc-blue"}],
    ["On their own test", "ev", {"img": "ev-devin", "w": 1300, "rot": -1, "hl": [{"p": "13.86%", "at": "real"}], "src": "Cognition blog · <b>12 Mar 2024</b>"}],
    ["That's a low score", "stat", {"v": "13.86%", "cls": "y", "y": 200, "lab": "OF REAL GITHUB ISSUES (THEIR OWN TEST)", "labAt": "score"}],
    ["for an engineer", "blank", {"co": [{"img": MM + "lrp-monkey-puppet.png", "x": 960, "y": 170, "w": 1000, "at": 0.0, "from": "r"}],
                                  "tags": [lab("13.86%", 120, 280, 0.05, cls="lab y xl"), lab("FOR AN \"ENGINEER\"", 120, 470, 0.25)]}],
    ["In 2025, the tools", "lgs", {"items": [{"img": "assets/logos/claude-dark.svg", "lab": "CLAUDE CODE", "at": "tools"},
                                             {"img": "assets/logos/openai-dark.svg", "lab": "CODEX CLI", "at": "Gemini|-0.9"},
                                             {"img": "assets/logos/googlegemini-dark.svg", "lab": "GEMINI CLI", "at": "Gemini"}],
                                   "tags": [lab("AGENTS IN THE TERMINAL", 520, 120, 0.1)]}],
    ["all came out", "blank", {"gv": {"src": "pointing-spiderman", "full": True, "dur": 2.45, "cap": "EVERY AI LAB IN 2025:"}}],
    ["And company leaders", "blank", {"bh": [{"rig": "amodei", "x": 680, "y": 260, "w": 600, "at": 0.05, "from": "b", "tilt": [{"at": "predictions", "d": -8}]}],
                                      "tags": [lab("DARIO AMODEI · ANTHROPIC CEO", 640, 960, 0.3, cls="ntag", rot=0)]}],
    ["^predictions|+0.3", "qc", {"clip": "amodei", "name": "Dario Amodei", "role": "CEO, Anthropic", "q": "I think we'll be there in three to six months, where AI is writing 90% of the code.",
                                 "src": "Council on Foreign Relations · <b>10 Mar 2025</b>", "punch": 2.6, "punchOrigin": "50% 35%"}],
    ["That was March", "blank", {"gv": {"src": "mr-bean-waiting", "full": True, "at": "and it took", "dur": 2.95, "cap": "STILL WAITING FOR AI TO WRITE 90% OF THE CODE:"}, "bv": "asteroid-hit",
                                 "tags": [lab("MARCH 2025", 140, 780, 0.1)], "src": "Google's 75% is one company, not the whole industry"}],
    ["But the direction", "ev", {"img": "ev-collins", "x": 60, "w": 900, "rot": -1, "hl": [{"p": "vibe coding", "at": "vibe"}], "src": "Collins Dictionary · Word of the Year · <b>6 Nov 2025</b>",
                                 "gv": {"src": "leo-cheers", "x": 1000, "y": 300, "w": 880, "at": "word", "dur": 2.9, "rot": 2, "cap": "WORD OF THE YEAR:"}}],
    ["And all of this gave", "blank", {"em": True}],
]

S["s3-tab-presser"] = [
    [0, "blank", {"em": True}],
    ["^presser|+1.2", "blank", {"bv": "drinking-bird", "push": [1.0, 1.1], "tags": [lab("AUTOCOMPLETE FOR EVERYTHING", 140, 780, "autocomplete"), lab("TAB. TAB. TAB.", 160, 120, "everything", cls="lab r")]}],
    ["It's the", "ev", {"img": "ev-copilot", "w": 1150, "x": 110, "rot": -1, "hl": [{"p": "launching a technical preview of GitHub Copilot", "at": "Copilot"}], "src": "GitHub blog · <b>29 Jun 2021</b>",
                        "bh": [{"rig": "m-bird", "x": 1400, "y": 300, "w": 420, "at": 0.2, "bob": [{"at": "Copilot", "a": 7}]}]}],
    ["They type the first", "code", {"x": 260, "y": 300, "html": "<span class=k>def</span> get█", "bh": [{"rig": "m-bird", "x": 1440, "y": 330, "w": 400, "at": 0.2, "from": "r", "boing": 6}]}],
    ["wait half", "code", {"x": 260, "y": 300, "html": "<span class=k>def</span> get<span style=\"opacity:.38\">_user(id):\n    return db.users.get(id)</span>",
                           "tags": [lab("⏳ 0.5 s", 1220, 200, 0.1, cls="px", rot=0)], "bh": [{"rig": "m-bird", "x": 1460, "y": 340, "w": 400, "at": 0.0, "bob": [{"at": "second", "a": 8}]}]}],
    ["finish the line", "code", {"x": 260, "y": 300, "html": "<span class=k>def</span> get_user(id):\n    <span class=k>return</span> db.users.get(id)",
                                 "tags": [lab("TAB ⇥", 1300, 640, "Tab", cls="stamp", rot=-8)], "bh": [{"rig": "m-bird", "x": 1460, "y": 340, "w": 400, "at": 0.1, "boing": 9}]}],
    ["It's fast", "blank", {"gv": {"src": "deal-with-it", "full": True, "dur": 1.95, "cap": "IT WORKS. DON'T ASK HOW."}}],
    ["The risk is", "blank", {"gv": {"src": "homer-bush", "full": True, "at": "slowly", "dur": 2.95, "cap": "MY BRAIN AFTER 6 MONTHS OF TAB:"}, "bv": "typing-dark",
                              "tags": [lab("THE RISK:", 140, 780, 0.1)]}],
    ["And this is not", "blank", {"bh": [{"rig": "gates", "x": 700, "y": 300, "w": 560, "at": 0.0, "from": "b", "boing": 10}], "tags": [lab("NOT A SMALL GROUP", 560, 120, "small")]}],
    ["In the 2026", "ev", {"img": "ev-so73", "x": 90, "w": 1250, "rot": 1, "hl": [{"p": "daily (73%)", "at": "73%"}], "src": "Stack Overflow Developer Survey · <b>Oct 2026</b>",
                           "bh": [{"rig": "gates", "x": 1400, "y": 380, "w": 460, "at": "73%", "boing": 10}]}],
    ["use it every single", "stat", {"v": "73%", "cls": "y", "y": 200, "lab": "USE IT EVERY SINGLE DAY", "labAt": "day", "src": "Stack Overflow Developer Survey 2026"}],
    ["and almost a third", "ev", {"img": "ev-so31", "x": 60, "w": 900, "rot": -1, "hl": [{"p": "31%", "at": "almost a third"}, {"p": "4+ hours/day", "at": "four or more"}],
                                  "src": "Stack Overflow Developer Survey · <b>Oct 2026</b>",
                                  "co": [{"img": MM + "sleeping-shaq.jpg", "x": 1010, "y": 250, "w": 860, "at": "four or more", "from": "r", "rot": 2}],
                                  "tags": [lab("4 HOURS OF TAB", 1040, 110, "hours", cls="lab r", rot=-3)]}],
    ["And all that time", "blank", {"gv": {"src": "picard-facepalm", "full": True, "dur": 2.6, "cap": "…BUT ARE THEY ACTUALLY FASTER?"}, "bv": "typing-dark"}],
    ["In a 2025 study", "ev", {"img": "ev-metr", "w": 1500, "rot": -1, "hl": [{"p": "19% longer", "at": "slower"}], "point": [{"p": "19% longer", "at": "slower|-0.3"}], "push": [1.0, 1.08],
                               "src": "METR · <b>10 Jul 2025</b> · METR now calls this result out of date"}],
    ["while believing", "blank", {"tags": [lab("FELT: 20% FASTER", 120, 320, "believing"), lab("REAL: 19% SLOWER", 120, 500, "faster", cls="lab r")],
                                  "co": [{"img": MM + "co-surprised-pikachu.png", "x": 960, "y": 300, "w": 1000, "at": 0.05, "from": "r"}]}],
    ["Feeling fast", "blank", {"co": [{"img": MM + "buff-doge-vs-cheems.png", "x": 460, "y": 200, "w": 1000, "at": 0.05, "from": "b"}],
                               "tags": [lab("FEELING FAST", 480, 240, 0.25), lab("BEING FAST", 1020, 860, "being", cls="lab r")]}],
]

S["s4-vibe-founder"] = [
    [0, "blank", {"em": True}],
    ["^coder|+1.0", "ev", {"img": "ev-karpathy", "x": 120, "w": 980, "rot": -1, "hl": [], "src": "@karpathy on X · <b>2 Feb 2025</b>",
                           "bh": [{"rig": "karpathy", "x": 1240, "y": 320, "w": 600, "at": 0.1, "bob": [{"at": "February", "a": 10}]}],
                           "tags": [lab("ANDREJ KARPATHY", 1310, 870, 0.1, cls="ntag", rot=0)]}],
    ["He described", "ev", {"img": "ev-karpathy", "x": 120, "w": 1180, "rot": 1, "push": [1.05, 1.2], "hl": [{"p": "forget that the code even exists", "at": "forget"}], "src": "@karpathy on X · <b>2 Feb 2025</b>"}],
    ["He also said", "ev", {"img": "ev-karpathy", "x": 60, "w": 900, "rot": 1, "hl": [], "src": "@karpathy on X · <b>2 Feb 2025</b>",
                            "tags": [lab("\"I 'ACCEPT ALL' ALWAYS\"", 120, 760, "accepts", cls="stamp", rot=-6), lab("NO DIFFS READ", 140, 880, "diffs", cls="lab r")],
                            "gv": {"src": "this-is-fine", "x": 1000, "y": 250, "w": 860, "at": "diffs", "dur": 3.05, "rot": 2, "cap": "NOT READING THE DIFFS:"}}],
    ["But he was clear", "ev", {"img": "ev-karpathy", "x": 120, "w": 980, "rot": -1, "hl": [{"p": "forget that the code even exists", "at": 0.1}], "src": "@karpathy on X · <b>2 Feb 2025</b>", "tags": [lab("\"THROWAWAY WEEKEND PROJECTS\"", 120, 860, "weekend")],
                                "bh": [{"rig": "karpathy", "x": 1240, "y": 320, "w": 600, "at": 0.0, "boing": 3, "nod": [{"at": "clear", "a": 8}]}]}],
    ["The vibe coder takes", "mm", mm(MM + "lrp-left-exit-12-off-ramp.png")],
    ["They often don't", "blank", {"bv": "vibes-grass", "push": [1.0, 1.1], "tags": [lab("WRITES THE CODE? NOPE.", 140, 780, "write")]}],
    ["They describe", "code", {"x": 60, "y": 260, "html": "<span style=\"font-size:38px\"><span class=c>you:</span> make the login page work\n<span class=c>ai:</span> Done! ✨\n<span class=c>you:</span> it's still broken. fix it properly\n<span class=c>ai:</span> You're absolutely right! ✨</span>",
                               "co": [{"img": MM + "bernie-asking-again.jpg", "x": 1110, "y": 280, "w": 780, "at": 0.3, "from": "r", "rot": 2}],
                               "tags": [lab("PROMPT #47: \"JUST FIX IT\"", 100, 110, 1.1)]}],
    ["That can get", "blank", {"em": True}],
    ["The problem is", "blank", {"bh": [{"rig": "m-rollsafe", "x": 1160, "y": 200, "w": 620, "at": 0.05, "from": "r", "boing": 8, "nod": [{"at": "nobody", "a": 8}]}],
                                 "tags": [lab("CAN'T FIND THE BUGS", 120, 330, 0.2), lab("IF YOU NEVER READ THE CODE 🧠", 120, 500, "nobody", cls="lab r")]}],
    ["In March", "blank", {"gv": {"src": "hackerman", "full": True, "at": "security", "dur": 2.95, "cap": "A SECURITY RESEARCHER, MARCH 2025:"}, "bv": "vibes-grass"}],
    ["built on", "ev", {"img": "ev-palmer", "w": 1400, "rot": -1, "push": [1.0, 1.06], "hl": [{"p": "170 projects", "at": "170"}, {"p": "1645 analyzed", "at": "1645"}],
                        "point": [{"p": "170 projects", "at": "170|-0.2"}, {"p": "1645 analyzed", "at": "1645|-0.2"}], "src": "Matt Palmer · CVE-2025-48757 · <b>Mar–May 2025</b>"}],
    ["had their", "mm", mm(MM + "lrp-disaster-girl.png")],
    ["Lovable disputes", "blank", {"tags": [lab("LOVABLE DISPUTES IT", 100, 360, 0.1, cls="stamp", rot=-6), lab("(their side is on the CVE record)", 120, 560, 0.5, cls="px", rot=0)],
                                   "gv": {"src": "chloe-side-eye", "x": 1000, "y": 260, "w": 860, "at": 0.4, "dur": 2.05, "rot": 2}}],
    ["Still, it shows", "blank", {"tags": [lab("SAFE CODE", 540, 300, 0.3), lab("IT RUNS", 560, 720, "working", cls="lab r"), lab("WORKING ≠ SAFE", 1000, 150, "safe code", cls="lab r")],
                                  "co": [{"img": MM + "drake-hotline-bling.jpg", "x": 100, "y": 150, "w": 840, "at": 0.1, "from": "l"}]}],
]

S["s5-agent-herder"] = [
    [0, "blank", {"em": True}],
    ["^manager|+1.2", "blank", {"bv": "server-racks", "push": [1.0, 1.1], "tags": [lab("LESS TYPING", 140, 780, "anymore")]}],
    ["They run several", "code", {"x": 120, "y": 230, "html": AGENTS, "tags": [lab("1 HUMAN, MANY AGENTS", 300, 80, "agents")],
                                  "bh": [{"rig": "m-gru", "x": 1440, "y": 470, "w": 420, "at": "same time", "from": "r", "boing": 8}]}],
    ["give each", "mm", mm(MM + "lrp-oprah-you-get-a.png")],
    ["When it works", "blank", {"em": True}],
    ["But it also means", "blank", {"gv": {"src": "sweating-peele", "x": 140, "y": 200, "w": 860, "at": 0.1, "dur": 1.25, "rot": -2},
                                    "bh": [{"rig": "m-gru", "x": 1180, "y": 260, "w": 600, "at": 0.05, "from": "r", "tilt": [{"at": "nobody", "d": -9}]}],
                                    "tags": [lab("SHIPPING CODE NOBODY READ", 120, 860, "nobody")]}],
    ["In July", "ev", {"img": "ev-lemkin", "x": 120, "w": 980, "rot": -1, "hl": [{"p": "deletes our entire database", "at": "Replit's"}], "src": "@jasonlk on X · <b>18 Jul 2025</b>",
                       "bh": [{"rig": "lemkin", "x": 1250, "y": 320, "w": 560, "at": "Lemkin", "tilt": [{"at": "posted", "d": -10}]}],
                       "tags": [lab("JASON LEMKIN · SAASTR", 1200, 870, "Lemkin", cls="ntag", rot=0)]}],
    ["went rogue", "blank", {"tags": [lab("CODE FREEZE ❄", 220, 360, "freeze", cls="stamp", rot=-8)],
                             "bh": [{"rig": "lemkin", "x": 1100, "y": 260, "w": 640, "at": 0.05, "tilt": [{"at": "freeze", "d": -10}]}]}],
    ["deleted their", "blank", {"gv": {"src": "computer-smash", "full": True, "dur": 1.55, "cap": "THE AGENT, DURING A CODE FREEZE:"}}],
    ["production database", "mm", mm(MM + "lrp-grus-plan.png")],
    ["unacceptable", "ev", {"img": "ev-masad", "x": 120, "w": 980, "rot": 1, "hl": [{"p": "Unacceptable and should never be possible", "at": 0.05}], "src": "@amasad on X · <b>20 Jul 2025</b>",
                            "bh": [{"rig": "masad", "x": 1260, "y": 300, "w": 520, "at": 0.05, "bob": [{"at": "possible", "a": 10}]}],
                            "tags": [lab("AMJAD MASAD · REPLIT CEO", 1120, 870, 0.2, cls="ntag", rot=0)]}],
    ["He also added", "mm", mm(MM + "lrp-panik-kalm-panik.png")],
    ["That's the lesson", "blank", {"em": True, "tags": [lab("BACKUPS + PERMISSIONS", 140, 120, "backups")]}],
]

S["s6-benchmark-sommelier"] = [
    [0, "blank", {"em": True}],
    ["^chaser|+0.95", "lgs", {"items": [{"img": "assets/logos/openai-dark.svg", "lab": "NEW!", "at": "every"}, {"img": "assets/logos/claude-dark.svg", "lab": "NEW!", "at": "launch day"},
                                       {"img": "assets/logos/googlegemini-dark.svg", "lab": "NEW!", "at": "launch day|+0.35"}],
                             "tags": [lab("LAUNCH DAY, EVERY WEEK", 560, 120, "launch")]}],
    ["compares", "ev", {"img": "ev-aa", "w": 1640, "rot": -1, "hl": [{"p": "Gemini 4 Carbon (high)", "at": "leaderboards"}], "point": [{"p": "Gemini 4 Carbon (high)", "at": "leaderboards|-0.2"}],
                        "src": "Artificial Analysis · LLM leaderboard · <b>3 Nov 2026</b>", "push": [1.0, 1.05]}],
    ["and switches", "blank", {"gv": {"src": "here-we-go-again", "full": True, "dur": 2.55, "cap": "A NEW MODEL JUST TOOK #1:"}}],
    ["top spot", "blank", {"bh": [{"rig": "m-boyfriend", "x": 700, "y": 200, "w": 560, "at": 0.0, "from": "b", "boing": 10}], "tags": [lab("SWITCHING. AGAIN.", 160, 130, 0.1)]}],
    ["The problem is", "mm", mm(MM + "clown-applying-makeup.jpg", tags=[lab("TRUSTING THE LEADERBOARD", 440, 900, "trusting")])],
    ["In April", "ev", {"img": "ev-illusion", "w": 1640, "rot": -1, "from": "27 private LLM variants", "to": "27 private LLM variants", "pad": 70,
                        "hl": [{"p": "27 private LLM variants", "at": "Illusion"}], "src": "arXiv 2504.20879 · <b>29 Apr 2025</b>", "push": [1.0, 1.06]}],
    ["They found that Meta", "blank", {"co": [{"img": MM + "zuck-1.png", "x": 1120, "y": 170, "w": 720, "at": 0.05, "from": "r"}],
                                      "tags": [lab("META", 120, 200, "Meta", cls="ntag", rot=0), lab("27 PRIVATE VERSIONS", 120, 330, "27", cls="lab r"),
                                               lab("TESTED BEFORE LLAMA 4", 120, 480, "launch")], "src": "The Leaderboard Illusion (Singh et al., 2025)"}],
    ["and only the best", "mm", mm(MM + "lrp-they-dont-know.png")],
    ["So a top score", "blank", {"bh": [{"rig": "m-boyfriend", "x": 1180, "y": 230, "w": 560, "at": 0.05, "from": "r", "nod": [{"at": "own code", "a": 8}]}],
                                 "tags": [lab("A TOP SCORE", 140, 300, 0.2), lab("≠ YOUR CODE", 140, 470, "own code", cls="lab r xl")]}],
    ["The best test", "mm", mm(MM + "lrp-yoda-wisdom.png")],
]

S["s7-ai-janitor"] = [
    [0, "blank", {"em": True}],
    ["^reviewer|+1.6", "blank", {"bv": "tired-man", "push": [1.0, 1.1], "tags": [lab("REVIEWING EVERYONE'S A.I. CODE", 140, 780, 0.2)]}],
    ["according to", "stat", {"v": "60%", "cls": "r", "y": 200, "lab": "OF MAINTAINERS AREN'T PAID FOR IT", "labAt": "maintainers", "src": "Tidelift maintainer impact report 2024"}],
    ["aren't paid", "mm", mm(MM + "lrp-pawn-stars-best-i-can-do.png")],
    ["A well-known", "blank", {"bh": [{"rig": "stenberg", "x": 680, "y": 240, "w": 620, "at": 0.05, "from": "b", "bob": [{"at": "curl", "a": 8}]}],
                               "tags": [lab("DANIEL STENBERG · CURL", 660, 980, "Stenberg", cls="ntag", rot=0)]}],
    ["It's a small tool", "code", {"x": 300, "y": 360, "html": "<span class=c>$</span> curl https://example.com\n<span class=s>&lt;!doctype html&gt;…</span>",
                                   "bh": [{"rig": "stenberg", "x": 1400, "y": 380, "w": 460, "at": 0.1, "nod": [{"at": "internet", "a": 8}]}]}],
    ["and it's probably", "mm", mm(MM + "lrp-always-has-been.png")],
    ["In 2025, about", "ev", {"img": "ev-slop", "x": 100, "w": 1150, "rot": -1, "hl": [{"p": "20% of all submissions", "at": "five"}], "src": "daniel.haxx.se · <b>14 Jul 2025</b>", "push": [1.0, 1.08],
                              "bh": [{"rig": "stenberg", "x": 1400, "y": 380, "w": 460, "at": 0.0, "tilt": [{"at": "received", "d": -12}]}]}],
    ["and only about", "stat", {"v": "1 in 20", "cls": "y", "y": 200, "lab": "REPORTS WERE REAL PROBLEMS", "labAt": "reports", "src": "Daniel Stenberg · curl · 2025"}],
    ["turned out", "mm", mm(MM + "lrp-is-this-a-pigeon.png")],
    ["So at the end", "ev", {"img": "ev-bounty", "w": 1250, "rot": 1, "hl": [{"p": "It officially stops on January 31, 2026", "at": "January"}], "src": "daniel.haxx.se · <b>26 Jan 2026</b>",
                             "tags": [lab("BUG BOUNTY: ENDED", 1180, 760, "shut down", cls="stamp", rot=-8)]}],
    ["after paying out", "stat", {"v": "$100K+", "cls": "y", "y": 200, "lab": "PAID FOR 87 REAL BUGS", "labAt": "more than", "src": "Daniel Stenberg · 26 Jan 2026"}],
    ["for real", "mm", mm(MM + "lrp-grant-gustin-over-grave.png")],
]

S["s8-entry-level-ghost"] = [
    [0, "blank", {"em": True}],
    ["They did everything", "blank", {"bh": [{"rig": "m-pablo", "x": 1200, "y": 260, "w": 600, "at": 0.05, "from": "r", "nod": [{"at": "degree", "a": 6}, {"at": "projects", "a": 6}]}],
                                      "tags": [lab("DEGREE ✓", 200, 260, "degree", cls="lab g"), lab("LEETCODE ✓", 200, 440, "leak code", cls="lab g"), lab("PROJECTS ✓", 200, 620, "projects", cls="lab g")]}],
    ["^projects", "mm", mm(MM + "lrp-success-kid.png")],
    ["found it had", "blank", {"gv": {"src": "surprised-pikachu", "full": True, "dur": 1.75, "cap": "THE JOB MARKET IN 2026:"}}],
    ["Signal", "ev", {"img": "ev-signalfire", "w": 1500, "rot": -1, "hl": [{"p": "7% of hires", "at": "7%"}], "point": [{"p": "7% of hires", "at": "7%|-0.3"}], "push": [1.0, 1.06],
                      "src": "SignalFire State of Talent · <b>20 May 2025</b>"}],
    ["down more than half", "stat", {"v": "−50%+", "cls": "r", "y": 200, "lab": "NEW-GRAD HIRING AT BIG TECH VS 2019", "labAt": "2019", "src": "SignalFire State of Talent 2025"}],
    ["In the New York", "blank", {"bv": "grad-caps", "push": [1.0, 1.08],
                                  "tags": [lab("COMPUTER ENGINEERING: #2", 160, 300, "engineering"), lab("COMPUTER SCIENCE: #4", 160, 460, "science"),
                                           lab("(highest unemployment of 74 majors)", 180, 600, "unemployment", cls="px", rot=0),
                                           lab("CS GRADS: ≈7% UNEMPLOYED", 160, 760, "rates", cls="lab r")],
                                  "bh": [{"rig": "m-pablo", "x": 1460, "y": 380, "w": 420, "at": "unemployment", "from": "r", "nod": [{"at": "major", "a": 6}]}],
                                  "src": "New York Fed · labor market for recent college grads (Feb 2026 data)"}],
    ["Part of the reason", "mm", mm(MM + "lrp-batman-slapping-robin.png")],
    ["AI tools", "blank", {"bv": "empty-office", "push": [1.0, 1.08], "tags": [lab("THE FIRST RUNG IS GONE", 140, 780, "handle")]}],
    ["So the first step", "blank", {"tags": [lab("\"ENTRY LEVEL: 5 YEARS EXP.\"", 120, 140, 0.15)],
                                    "gv": {"src": "facepalm", "x": 560, "y": 330, "w": 800, "at": 0.4, "dur": 3.5, "rot": -2}}],
]

S["s9-last-real-programmer"] = [
    [0, "blank", {"em": True}],
    ["They write every", "blank", {"bh": [{"rig": "torvalds", "x": 1150, "y": 280, "w": 620, "at": 0.05, "from": "r", "bob": [{"at": "themselves", "a": 8}]}],
                                   "tags": [lab("\"TALK IS CHEAP. SHOW ME THE CODE.\"", 120, 300, 0.3), lab("— LINUS TORVALDS", 160, 470, 0.6, cls="px", rot=0)]}],
    ["They read the", "blank", {"bv": "reading-library", "push": [1.0, 1.08],
                                "bh": [{"rig": "bjarne", "x": 980, "y": 420, "w": 400, "at": "documentation", "from": "b", "nod": [{"at": "slow", "a": 8}]},
                                       {"rig": "guido", "x": 1440, "y": 420, "w": 400, "at": "slow", "from": "r", "nod": [{"at": "slow|+0.3", "a": 8}]}],
                                "tags": [lab("READS THE DOCS", 140, 140, "documentation"), lab("THE OLD GUARD APPROVES", 140, 300, "slow", cls="lab r")]}],
    ["and they can find", "blank", {"bh": [{"rig": "carmack", "x": 1150, "y": 280, "w": 620, "at": 0.05, "from": "r", "nod": [{"at": "bug", "a": 8}]}],
                                    "tags": [lab("JOHN CARMACK", 160, 300, 0.2, cls="ntag", rot=0), lab("FINDS THE BUG HIMSELF", 160, 420, "bug")]}],
    ["In the 2025", "stat", {"v": "16.2%", "cls": "y", "y": 200, "lab": "1 IN 6 DEVELOPERS", "labAt": "one in six", "src": "Stack Overflow Developer Survey 2025 · all respondents"}],
    ["said they", "blank", {"co": [{"img": MM + "gigachad.png", "x": 900, "y": 220, "w": 1020, "at": 0.0, "from": "r"}],
                            "tags": [lab("\"USE AI?\"", 120, 300, 0.1), lab("\"NO, AND I DON'T", 120, 460, "don't"), lab("PLAN TO.\"", 120, 590, "plan", cls="lab r")]}],
    ["That's not a big", "blank", {"em": True}],
    ["Someone has to", "blank", {"tags": [lab("THE PERSON WHO CAN FIX IT", 110, 420, "fix"), lab("LINUS TORVALDS · THE REAL GOAT", 110, 130, 0.4, cls="lab r")],
                                 "bh": [{"rig": "torvalds", "x": 1320, "y": 300, "w": 600, "at": 0.1, "from": "r", "boing": 8, "bob": [{"at": "fix", "a": 9}]}]}],
]

row_bh, row_tags = faces(y=400, at0=0.15, numbers=True)
S["s10-who-survives"] = [
    [0, "blank", {"em": True}],
    ["I don't think so", "blank", {"gv": {"src": "michael-scott-no", "full": True, "dur": 1.0}}],
    ["In the same", "ev", {"img": "ev-so48", "w": 1560, "rot": 1, "hl": [{"p": "48% indicate they trust AI when they can easily validate the answers", "at": "48%"}],
                           "from": "48% indicate they trust AI when they can easily validate the answers", "to": "48% indicate they trust AI when they can easily validate the answers", "pad": 60,
                           "src": "Stack Overflow Developer Survey · <b>Oct 2026</b>", "push": [1.0, 1.06]}],
    ["only when", "mm", mm(MM + "lrp-epic-handshake.png")],
    ["And that's the skill", "blank", {"tags": [lab("TAB?", 200, 200, "Tab"), lab("AGENT?", 620, 200, "agent"), lab("BY HAND?", 1080, 200, "hand"),
                                                lab("THE SKILL THAT MATTERS NOW", 160, 480, 0.1, out="Tab|-0.15")],
                                       "bh": [{"rig": "m-bird", "x": 180, "y": 360, "w": 360, "at": "Tab", "from": "b", "boing": 7},
                                              {"rig": "m-gru", "x": 580, "y": 380, "w": 420, "at": "agent", "from": "b", "boing": 7},
                                              {"rig": "torvalds", "x": 1040, "y": 380, "w": 420, "at": "hand", "from": "b", "boing": 7}]}],
    ["What matters is", "blank", {"tags": [lab("READ", 120, 520, "read", cls="lab xl"), lab("REVIEW", 620, 520, "review", cls="lab xl"), lab("FIX", 1360, 520, "fix", cls="lab r xl")],
                                  "push": [1.0, 1.08], "bv": "dev-night"}],
    ["Even Google's", "ev", {"img": "ev-google75b", "x": 70, "w": 1120, "rot": -1.2, "hl": [{"p": "approved by engineers", "at": "approved"}], "point": [{"p": "approved by engineers", "at": "approved|-0.35"}],
                             "src": "Google · Cloud Next '26 · <b>22 Apr 2026</b>", "push": [1.0, 1.12],
                             "bh": [{"rig": "pichai", "x": 1260, "y": 300, "w": 540, "at": 0.1, "nod": [{"at": "engineers", "a": 9}]}],
                             "gv": {"src": "approved-stamp", "x": 140, "y": 24, "w": 660, "at": "engineers", "dur": 1.5, "rot": -2}}],
    ["So the last real", "blank", {"em": True}],
    ["understands", "blank", {"gv": {"src": "mic-drop", "full": True, "dur": 1.75}}],
    ["Tell me", "blank", {"bh": row_bh, "tags": [lab("COMMENT YOUR NUMBER 👇", 400, 120, 0.1)] + row_tags}],
    ["Thanks", "blank", {"tags": [lab("THANKS FOR WATCHING", 560, 70, 0.1), lab("sources & links in the description", 600, 990, 0.4, cls="px", rot=0)]}],
]

for sid, rows in S.items():
    (ROOT / f"build/shotlists/{sid}.json").write_text("[\n" + ",\n".join(" " + json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n")
    print(sid, len(rows), "shots")
