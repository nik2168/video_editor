"""Bake meme captions into copies of the library templates (assets/img/memes/<name>.* -> assets/img/memes/lrp-<name>.png).
Boxes are fractions of the image (x0, y0, x1, y1); text auto-fits (wrapped, centred). style: imp = white Impact + black stroke, ink = black bold.
usage: .venv/bin/python build/memes/bake.py      (2026-11-03 retention pass)"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

M = Path(__file__).resolve().parents[2] / "assets/img/memes"
IMPACT, INK = "/System/Library/Fonts/Supplemental/Impact.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
MEMES = {
    "x-x-everywhere.jpg": [("AI CODE", (0.02, 0.02, 0.98, 0.2), "imp"), ("AI CODE EVERYWHERE", (0.02, 0.8, 0.98, 0.98), "imp")],
    # no skeleton / skeptical-kid picks (user rule, memory explainer-meme-cadence)
    "monkey-puppet.jpg": [("WHEN THE \"AI ENGINEER\" SOLVES 13.86%", (0.04, 0.04, 0.96, 0.34), "ink")],
    "epic-handshake.jpg": [("48% OF DEVELOPERS", (0.25, 0.02, 0.75, 0.16), "imp"), ("TRUSTING AI", (0.02, 0.62, 0.42, 0.8), "imp"), ("CHECKING THE ANSWER", (0.58, 0.62, 0.98, 0.8), "imp")],
    "left-exit-12-off-ramp.jpg": [("WEEKEND PROJECT", (0.30, 0.06, 0.56, 0.2), "imp"), ("REAL PRODUCT", (0.57, 0.06, 0.8, 0.2), "imp"),
                                  ("VIBE CODERS", (0.25, 0.78, 0.75, 0.92), "imp")],
    "disaster-girl.jpg": [("SHIPPED IT", (0.03, 0.02, 0.97, 0.2), "imp"), ("THE DATABASE IS PUBLIC", (0.03, 0.82, 0.97, 0.98), "imp")],
    "oprah-you-get-a.jpg": [("YOU GET A TASK!", (0.03, 0.02, 0.97, 0.2), "imp"), ("AND YOU GET A TASK!", (0.03, 0.8, 0.97, 0.98), "imp")],
    "grus-plan.jpg": [("RUN 6 AGENTS", (0.29, 0.07, 0.48, 0.43), "ink"), ("APPROVE EVERY PR", (0.79, 0.07, 0.985, 0.43), "ink"),
                      ("AGENT DELETES THE PROD DATABASE", (0.29, 0.57, 0.48, 0.93), "ink"), ("AGENT DELETES THE PROD DATABASE", (0.79, 0.57, 0.985, 0.93), "ink")],
    "panik-kalm-panik.png": [("THE AGENT DELETED THE PROD DATABASE", (0.03, 0.03, 0.47, 0.31), "ink"), ("WE HAVE BACKUPS", (0.03, 0.36, 0.47, 0.64), "ink"),
                             ("WHEN DID WE LAST TEST THE BACKUPS?", (0.03, 0.69, 0.47, 0.97), "ink")],
    "they-dont-know.png": [("THEY DON'T KNOW META TESTED 27 PRIVATE VERSIONS", (0.34, 0.02, 0.99, 0.24), "ink")],
    "yoda-wisdom.jpg": [("TEST ON YOUR OWN CODE, YOU MUST", (0.03, 0.8, 0.97, 0.98), "imp")],
    "pawn-stars-best-i-can-do.jpg": [("MAINTAINER PAY: $0", (0.03, 0.02, 0.97, 0.18), "imp"), ("BEST I CAN DO", (0.03, 0.82, 0.97, 0.98), "imp")],
    "is-this-a-pigeon.jpg": [("MAINTAINER", (0.12, 0.62, 0.5, 0.74), "imp"), ("AI BUG REPORT", (0.6, 0.02, 0.98, 0.16), "imp"),
                             ("IS THIS A VULNERABILITY?", (0.03, 0.84, 0.97, 0.98), "imp")],
    "grant-gustin-over-grave.png": [("CURL BUG BOUNTY", (0.13, 0.25, 0.37, 0.36), "ink"), ("2019 - 2026", (0.14, 0.37, 0.36, 0.44), "ink")],
    "success-kid.jpg": [("DEGREE. LEETCODE. PROJECTS.", (0.03, 0.02, 0.97, 0.2), "imp"), ("READY FOR THE JOB MARKET", (0.03, 0.82, 0.97, 0.98), "imp")],
    "batman-slapping-robin.jpg": [("I'LL LEARN ON THE EASY TICKETS", (0.03, 0.03, 0.45, 0.2), "ink"), ("AI ALREADY DID THEM", (0.53, 0.03, 0.96, 0.2), "ink")],
    "always-has-been.png": [("WAIT, CURL IS ON MY PHONE?", (0.02, 0.03, 0.62, 0.2), "imp"), ("ALWAYS HAS BEEN", (0.6, 0.82, 0.99, 0.97), "imp")],
}


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}".strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def put(im, text, box, style):
    d = ImageDraw.Draw(im); W, H = im.size
    x0, y0, x1, y1 = box[0] * W, box[1] * H, box[2] * W, box[3] * H
    face = IMPACT if style == "imp" else INK
    for size in range(int(y1 - y0), 8, -1):
        f = ImageFont.truetype(face, size)
        lines = wrap(d, text, f, x1 - x0)
        lh = size * 1.08
        if len(lines) * lh <= y1 - y0 and all(d.textlength(l, font=f) <= x1 - x0 for l in lines):
            break
    y = y0 + ((y1 - y0) - len(lines) * lh) / 2
    for l in lines:
        x = x0 + ((x1 - x0) - d.textlength(l, font=f)) / 2
        if style == "imp":
            d.text((x, y), l, font=f, fill="white", stroke_width=max(2, size // 12), stroke_fill="black")
        else:
            d.text((x, y), l, font=f, fill="#111")
        y += lh


for name, items in MEMES.items():
    im = Image.open(M / name).convert("RGB")
    if im.width < 900:  # small templates: bake the text at 2x so it stays crisp on screen
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    for text, box, style in items:
        put(im, text, box, style)
    out = M / f"lrp-{Path(name).stem}.png"
    im.save(out); print(out.name, im.size)
