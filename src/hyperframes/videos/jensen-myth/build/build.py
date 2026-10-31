"""Build index.html + assets/sfx.wav from build/transcript.json (word timings drive every cue).

    python3 build/build.py      (from the project root)
"""
import glob, json, subprocess
import numpy as np

W = json.load(open("build/transcript.json"))
SR = 48000
def t(i): return round(W[i]["start"], 2)
END = round(W[-1]["end"] + 0.8, 2)

# scene cuts sit just before the first word of each beat
C1, C2, C3, C4, C5 = 0, round(t(4) - 0.1, 2), round(t(13) + 0.85, 2), round(t(42) - 0.08, 2), round(t(55) - 0.08, 2)
SCENES = [("s1", C1, C2), ("s2", C2, C3), ("s3", C3, C4), ("s4", C4, C5), ("s5", C5, END)]

sfx = []
def cue(time, f, db, dur=None): sfx.append((time, f, db, dur))

def words(*items, cls="t", after=0):
    """items: (word_idx, TEXT[, extra class]) -> spans that pop on their spoken word (never before `after`)"""
    out = []
    for k, it in enumerate(items):
        i, text, extra = (*it, "")[:3]
        tt = round(max(t(i), after + 0.05 + k * 0.12), 2)
        out.append(f'<span class="w {cls} {extra}" data-t="{tt}">{text}</span>')
        cue(tt, "pop-hi.wav", -12)
    return " ".join(out)

def typed(i, text, step=0.06):
    out = []
    for k, ch in enumerate(text):
        tt = round(t(i) + k * step, 3)
        out.append(f'<i data-t="{tt}">{ch}</i>')
        cue(tt, "tick.wav", -10)
    return "".join(out)

def ring(n, rx, ry, w):
    out = []
    for k in range(n):
        a = 2 * np.pi * k / n
        x, y = rx * np.cos(a), ry * np.sin(a)
        rot = np.degrees(a) + 90
        out.append(f'<img class="bill" src="assets/img/bill.jpg" alt="" style="width:{w}px;left:{x - w / 2:.0f}px;top:{y - w * .21:.0f}px;--r:{rot:.0f}deg">')
    return "\n".join(out)

R = {
    "END": END, "C2": C2, "C3": C3, "C4": C4, "C5": C5,
    "D1": C2, "D2": round(C3 - C2, 2), "D3": round(C4 - C3, 2), "D4": round(C5 - C4, 2), "D5": round(END - C5, 2),
    # s1: stage
    "S1A": words((0, "EVERYONE"), (1, "THINKS")),
    "S1B": words((2, "JENSEN"), (3, "HUANG")),
    # s2: gold frame
    "S2A": words((4, "GOT"), (5, "RICH")),
    "S2RIB": typed(6, "GEFORCE", 0.07),
    "S2B": words((8, "GRAPHICS CARDS", "gold")),
    "S2C": words((9, "TO"), (10, "GAMERS", "gold")),
    # s3: bars
    "S3A": words((14, "LAST"), (15, "YEAR"), after=C3),
    "S3B": words((24, "SAME"), (27, "YEAR")),
    # s4: bill
    "S4A": words((44, "92¢", "gold big"), (46, "OF"), (47, "EVERY"), (48, "$1")),
    "S4B": words((51, "COMES"), (52, "FROM"), (53, "DATA", "green"), (54, "CENTERS", "green")),
    # s5: phone
    "S5A": words((62, "WORTH"), (63, "NEARLY")),
    "S5B": words((64, "$200", "gold"), (65, "BILLION", "gold")),
    "S5C": words((70, "STILL"), (71, "A"), (72, "GAMING", "gold"), (73, "COMPANY?")),
    "RING2": ring(18, 470, 640, 300),
    "RING5": ring(20, 520, 760, 300),
}

T = {"c2": C2, "c3": C3, "c4": C4, "c5": C5, "end": END,
     "gpu": t(7), "ringIn": t(9), "sign": t(11), "wrong": t(13),
     "bar1": t(16), "n1": t(18), "bar2": t(28), "n2": t(30), "x12": t(39),
     "wipe": t(44), "dc": t(53), "phone": C5 + 0.1, "count": t(58), "countEnd": t(66),
     "q": t(67), "cta": t(74)}
R["TIMING"] = json.dumps(T)

page = open("build/template.html").read()
for k, v in sorted(R.items(), key=lambda kv: -len(kv[0])):
    page = page.replace("%%" + k + "%%", str(v))
assert "%%" not in page, page[page.index("%%"):][:40]
open("index.html", "w").write(page)

# ---------- sfx cues beyond the per-word pops ----------
for _, a, _ in SCENES[1:]:
    cue(a - 0.12, "whoosh-short.mp3", -9)
cue(0.0, "rise.wav", -16, 1.2)
cue(T["gpu"], "swish-soft.wav", -10)
for k in range(18): cue(T["ringIn"] + k * 0.035, "swish.wav", -22, 0.25)
cue(T["sign"] - 0.05, "swish.wav", -8)
cue(T["sign"] + 0.25, "impact-bass-1.mp3", -10)
cue(T["wrong"], "sub-hit.wav", -4)
cue(T["bar1"], "rise.wav", -16, 0.8)
for k in range(8): cue(T["n1"] + k * 0.06, "tick-up.wav", -16)
cue(T["bar2"], "rise.wav", -10, 1.6)
for k in range(18): cue(T["n2"] + k * 0.05, "tick-up.wav", -15)
cue(T["x12"], "impact-bass-1.mp3", -6)
cue(T["wipe"], "swish-soft.wav", -8)
cue(T["dc"], "sparkle.mp3", -14)
cue(T["phone"], "swish.wav", -10)
for k in range(int((T["countEnd"] - T["count"]) / 0.07)): cue(T["count"] + k * 0.07, "tick.wav", -14)
cue(T["countEnd"], "chime.mp3", -8)
cue(T["q"], "sub-hit.wav", -8)
cue(T["cta"], "ui-click.wav", -6)

cache = {}
def load(f):
    if f not in cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", glob.glob("assets/sfx/" + f)[0], "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        cache[f] = np.frombuffer(raw, np.float32).reshape(-1, 2)
    return cache[f]
mix = np.zeros((int(END * SR) + SR, 2), np.float32)
for time, f, db, dur in sfx:
    a = load(f) * 10 ** (db / 20); s = int(max(time, 0) * SR)
    if dur:
        a = a[:int(dur * SR)] * np.linspace(1, 0, min(len(a), int(dur * SR)))[:, None] ** 2
    n = min(len(a), len(mix) - s); mix[s:s + n] += a[:n]
mix = np.tanh(mix * 0.9)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "assets/sfx.wav"],
               input=mix.tobytes(), check=True)
print(f"END {END}  cuts {C2} {C3} {C4} {C5}  {len(sfx)} sfx cues")
