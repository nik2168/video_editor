"""Bobblehead rig from a person cutout (hyperframes remove-background output).

    uv run -q --with "opencv-python-headless<5" --with pillow python src/hyperframes/kits/explainatory-motion/rig.py \
        <cutout.png> <project>/assets/img/rigs/<name> [--poly x,y x,y ...] [--pivot x,y] [--scale 0.5]

Writes body.png (head erased), head.png (head + a neck tube cut inside the jacket collar), collar.png (the jacket around
the neck, drawn ABOVE the head so an enlarged, wobbling neck tucks behind it), rig.json and preview.png (0 / +7 / -7 deg).
Auto mode finds the face with OpenCV's Haar cascade (OpenCV 5 dropped it - keep the <5 pin) and cuts by face proportions. When the preview shows collar on the
head or a cut chin, pass --poly (source px, clockwise, the neck at the bottom) and --pivot (base of the neck).
jensen-myth-v2 used: --poly 700,1000 2900,1000 2900,2380 2172,2410 2124,2670 2030,2868 1800,2905 1570,2868 1470,2720 1372,2420 700,2380 --pivot 1800,2860
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("cutout"); ap.add_argument("out")
ap.add_argument("--poly", nargs="+"); ap.add_argument("--pivot")
ap.add_argument("--scale", type=float, default=None, help="output scale (default: fit the body to <= 1700 px wide)")
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

im = Image.open(a.cutout).convert("RGBA")
W, H = im.size
arr = np.array(im)
alpha = arr[..., 3].astype(np.float32)
ys, xs = np.nonzero(alpha > 128)
top = int(ys.min())

if a.poly:
    poly = [tuple(float(v) for v in p.split(",")) for p in a.poly]
    pivot = tuple(float(v) for v in a.pivot.split(",")) if a.pivot else (sum(p[0] for p in poly) / len(poly), max(p[1] for p in poly) - 40)
    face = None
else:
    import cv2
    gray = cv2.cvtColor(arr[..., :3], cv2.COLOR_RGB2GRAY)
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = det.detectMultiScale(gray, 1.08, 6, minSize=(W // 14, W // 14))
    if not len(faces):
        det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
        faces = det.detectMultiScale(gray, 1.08, 5, minSize=(W // 14, W // 14))
    if not len(faces):
        raise SystemExit("no face found - pass --poly and --pivot (see the header)")
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    face = (int(x), int(y), int(w), int(h))
    cx, chin = x + w / 2, y + h * 1.04
    neck = chin + h * 0.20                               # the t-shirt neckline, inside the collar
    # wide above the cheekbones (hair, ears), then the jaw, then a neck tube - a jacket collar often rises beside the jaw
    poly = [(x - w * 0.95, top - 20), (x + w * 1.95, top - 20), (x + w * 1.95, y + h * 0.62), (cx + w * 0.47, y + h * 0.74),
            (cx + w * 0.40, chin - h * 0.10), (cx + w * 0.28, neck), (cx, neck + h * 0.04), (cx - w * 0.28, neck),
            (cx - w * 0.40, chin - h * 0.10), (cx - w * 0.47, y + h * 0.74), (x - w * 0.95, y + h * 0.62)]
    pivot = (cx, neck - h * 0.02)

hm = Image.new("L", (W, H), 0); ImageDraw.Draw(hm).polygon(poly, fill=255)
hm = np.array(hm.filter(ImageFilter.GaussianBlur(5))) / 255.0
head_a, body_a = alpha * hm, alpha * (1 - hm)
pxs, pys = [p[0] for p in poly], [p[1] for p in poly]
nw = (max(pxs) - min(pxs)) * 0.55                      # collar box around the neck
cm = Image.new("L", (W, H), 0)
ImageDraw.Draw(cm).rectangle((pivot[0] - nw * 0.9, pivot[1] - nw * 0.42, pivot[0] + nw * 0.9, pivot[1] + nw * 0.55), fill=255)
collar_a = body_a * (np.array(cm.filter(ImageFilter.GaussianBlur(14))) / 255.0)

pad = 40
BODY = (max(0, int(xs.min()) - pad), max(0, top - pad), min(W, int(xs.max()) + pad), min(H, int(ys.max()) + pad))
hy, hx = np.nonzero(head_a > 8)                       # tight box around the head pixels
HEAD = (max(0, int(hx.min()) - 4), max(0, int(hy.min()) - 4), min(W, int(hx.max()) + 4), min(H, int(hy.max()) + 4))
scale = a.scale or min(1.0, 1700 / (BODY[2] - BODY[0]))
rgb = arr[..., :3]
def save(al, name, box):
    img = Image.fromarray(np.dstack([rgb, np.clip(al, 0, 255).astype(np.uint8)]), "RGBA").crop(box)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    img.save(out / f"{name}.png", optimize=True)
    return img
body = save(body_a, "body", BODY); collar = save(collar_a, "collar", BODY); head = save(head_a, "head", HEAD)
rig = {"body": list(body.size), "head": list(head.size),
       "head_at": [round((HEAD[0] - BODY[0]) * scale, 1), round((HEAD[1] - BODY[1]) * scale, 1)],
       "pivot_in_head": [round((pivot[0] - HEAD[0]) * scale, 1), round((pivot[1] - HEAD[1]) * scale, 1)],
       "face": face, "source": str(a.cutout)}
(out / "rig.json").write_text(json.dumps(rig, indent=1))

# preview: head x1.42 about the pivot at 0 / +7 / -7 deg, collar on top, on studio blue
tiles = []
for ang in (0, 7, -7):
    bg = Image.new("RGBA", (body.width + 300, body.height + 400), (60, 90, 210, 255))
    ox, oy = 150, 400
    bg.alpha_composite(body, (ox, oy))
    s = 1.42
    h2 = head.resize((round(head.width * s), round(head.height * s)), Image.LANCZOS)
    pxh, pyh = rig["pivot_in_head"]
    c = int(max(h2.size) * 1.3)
    canvas = Image.new("RGBA", (2 * c, 2 * c), (0, 0, 0, 0)); canvas.alpha_composite(h2, (int(c - pxh * s), int(c - pyh * s)))
    canvas = canvas.rotate(ang, resample=Image.BICUBIC)
    bg.alpha_composite(canvas, (int(ox + rig["head_at"][0] + pxh - c), int(oy + rig["head_at"][1] + pyh - c)))
    bg.alpha_composite(collar, (ox, oy))
    tiles.append(bg.convert("RGB").resize((bg.width // 3, bg.height // 3)))
sheet = Image.new("RGB", (sum(t.width for t in tiles), tiles[0].height))
xo = 0
for t in tiles: sheet.paste(t, (xo, 0)); xo += t.width
sheet.save(out / "preview.png")
print(json.dumps(rig))
