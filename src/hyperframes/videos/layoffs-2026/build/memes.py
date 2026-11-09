"""Caption clean meme templates for layoffs-2026 v2 (Impact, white with black stroke) -> assets/img/memes/l26-*.png
usage: .venv/bin/python src/hyperframes/videos/layoffs-2026/build/memes.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parents[0] / "last-real-programmers-puck/assets/img/memes"
OUT = ROOT / "assets/img/memes"
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"


def fit(d, text, box, size):
    """largest font <= size whose wrapped text fits the box; returns (font, lines)"""
    x0, y0, x1, y1 = box
    while size > 10:
        f = ImageFont.truetype(IMPACT, size)
        words, lines, cur = text.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= x1 - x0 or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        if len(lines) * size * 1.08 <= y1 - y0 and all(d.textlength(l, font=f) <= x1 - x0 for l in lines):
            return f, lines
        size -= 2
    return ImageFont.truetype(IMPACT, 10), [text]


def cap(d, text, box, size, align="c", fill="white"):
    f, lines = fit(d, text, box, size)
    x0, y0, x1, y1 = box
    lh = f.size * 1.08
    y = y0 + ((y1 - y0) - lh * len(lines)) / 2
    for l in lines:
        w = d.textlength(l, font=f)
        x = x0 if align == "l" else (x0 + x1 - w) / 2
        d.text((x, y), l, font=f, fill=fill, stroke_width=0 if fill == "black" else max(2, f.size // 12), stroke_fill="black")
        y += lh


def make(name, src, scale, caps, panel=None):
    im = Image.open(SRC / src).convert("RGB")
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    if panel:  # white panel on the left (panik-kalm-panik), text in black
        W = im.width + panel
        bg = Image.new("RGB", (W, im.height), "white")
        bg.paste(im, (panel, 0))
        im = bg
    d = ImageDraw.Draw(im)
    for c in caps:
        cap(d, *c)
    im.save(OUT / f"l26-{name}.png")
    print(name, im.size)


make("oprah", "oprah-you-get-a.jpg", 2.2, [
    ("CANVA:", (40, 20, 1324, 170), 120),
    ("YOU GET 6 MONTHS' PAY! YOU GET A GRANT!", (40, 820, 1324, 1010), 96)])
make("pawn", "pawn-stars-best-i-can-do.jpg", 2.2, [
    ("MOST COMPANIES' EXIT PACKAGE:", (40, 16, 1333, 150), 96),
    ("BEST I CAN DO IS A \"THANK YOU\" EMAIL", (40, 620, 1333, 760), 92)])
make("boyfriend", "distracted-boyfriend.jpg", 1.2, [
    ("A.I. DATA CENTERS", (110, 330, 640, 520), 84),
    ("COMPANIES", (640, 170, 1060, 300), 84),
    ("THE SALARY BUDGET", (1060, 430, 1420, 640), 76)])
make("panik", "panik-kalm-panik.png", 1.6, [
    ("EVERYONE IS CUTTING JOBS", (24, 30, 430, 440), 80, "c", "black"),
    ("BIG IT COMPANIES ARE STILL HIRING", (24, 500, 430, 910), 72, "c", "black"),
    ("WIPRO: −6,716", (24, 970, 430, 1380), 80, "c", "black")])
make("always", "always-has-been.png", 1.8, [
    ("WAIT, IT'S NOT ALL A.I.?", (60, 30, 1668, 200), 110),
    ("ALWAYS HAS BEEN MONEY", (760, 760, 1700, 950), 100)])
make("pigeon", "is-this-a-pigeon.jpg", 1.0, [
    ("AN A.I. DATA COMPANY", (230, 700, 900, 880), 96),
    ("550 OF ITS OWN JOBS", (1050, 120, 1560, 330), 88),
    ("IS THIS AUTOMATION?", (60, 1190, 1527, 1400), 130)])
