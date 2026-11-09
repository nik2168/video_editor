"""Bobblehead rig from a person cutout (hyperframes remove-background output).

    uv run -q --no-project --python 3.11 --with mediapipe --with "opencv-python-headless<5" --with pillow \
        python src/hyperframes/kits/explainatory-motion/rig.py <cutout.png> <project>/assets/img/rigs/<name> [--poly x,y x,y ...] [--pivot x,y] [--scale 0.5]

Default (2026-11-01): a per-pixel head mask from MediaPipe's multiclass selfie segmenter (hair / face-skin / neck / clothes),
so the head is cut exactly at the jaw with hats, glasses, beards and long hair kept on it. --haar or --neck = the old polygon cut below.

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
ap.add_argument("--neck", action="store_true", help="old cut: head + a neck tube under a collar (default since 2026-11-01: head only, cut at the jaw)")
ap.add_argument("--haar", action="store_true", help="skip the segmentation model, use the old face-box polygon")
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

im = Image.open(a.cutout).convert("RGBA")
W, H = im.size
arr = np.array(im)
alpha = arr[..., 3].astype(np.float32)
ys, xs = np.nonzero(alpha > 128)
top = int(ys.min())

def seg_head():
    """Per-pixel head mask from MediaPipe's selfie_multiclass_256x256 (0 bg, 1 hair, 2 body-skin, 3 face-skin, 4 clothes, 5 others).
    Head = the face's connected region of: anything in the cutout above the chin except clothes (hats, glasses, ears),
    plus hair/face-skin below it (long hair, beards). Clothes and the neck stay on the body."""
    import cv2, mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    model = Path.home() / ".cache/mediapipe/selfie_multiclass_256x256.tflite"
    if not model.exists():
        import urllib.request
        model.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/"
                                   "float32/latest/selfie_multiclass_256x256.tflite", model)
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=str(model)), output_category_mask=True))
    flat = np.where(alpha[..., None] > 0, arr[..., :3], 128).astype(np.uint8)
    cat = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(flat))).category_mask.numpy_view().squeeze()
    inside = alpha > 40
    n, lab, st, _ = cv2.connectedComponentsWithStats(((cat == 3) & inside).astype(np.uint8))
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    fy, fx = np.nonzero(lab == k)
    fx0, fy0, fw, fh = (int(v) for v in st[k, :4])
    chin = float(np.percentile(fy, 99.5))
    yy = np.arange(H)[:, None]
    # clothes above the forehead line are hats (a grad cap is labelled clothes), so they stay on the head
    cand = inside & (((yy < chin) & ((cat != 4) | (yy < fy0 + fh * 0.15))) | np.isin(cat, (1, 3)))
    # thin strands from mid-face down (mic / headset cables, collar edges) - open them away there only, so hair edges above stay intact
    k = max(3, int(fh * 0.03) | 1)
    opened = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8)).astype(bool)
    cand = np.where(yy > fy0 + fh * 0.5, opened, cand)
    n, lab = cv2.connectedComponents(cand.astype(np.uint8))
    ids = np.bincount(lab[fy, fx], minlength=n); ids[0] = 0
    head = (lab == int(np.argmax(ids))).astype(np.uint8) * 255
    ff = np.pad(head, 1); cv2.floodFill(ff, None, (0, 0), 128)       # fill holes (eyes, mouth, glasses)
    head[ff[1:-1, 1:-1] == 0] = 255
    low = fx[fy > chin - fh * 0.06]
    pivot = (float(low.mean()), chin - fh * 0.04)
    return np.array(Image.fromarray(head).filter(ImageFilter.GaussianBlur(1.5))) / 255.0, pivot, (fx0, fy0, fw, fh)


segd = None
if a.poly:
    poly = [tuple(float(v) for v in p.split(",")) for p in a.poly]
    pivot = tuple(float(v) for v in a.pivot.split(",")) if a.pivot else (sum(p[0] for p in poly) / len(poly), max(p[1] for p in poly) - 40)
    face = None
elif not a.neck and not a.haar and (segd := seg_head()):
    hm, pivot, face = segd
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
    if not a.neck:   # head only (user note 2026-11-01): hair/ears above the cheekbones, then follow the jaw to the chin; neck stays on the body
        poly = [(x - w * 0.95, top - 20), (x + w * 1.95, top - 20), (x + w * 1.95, y + h * 0.50), (cx + w * 0.50, y + h * 0.62),
                (cx + w * 0.47, y + h * 0.80), (cx + w * 0.36, y + h * 0.95), (cx + w * 0.18, chin - h * 0.01), (cx, chin + h * 0.01),
                (cx - w * 0.18, chin - h * 0.01), (cx - w * 0.36, y + h * 0.95), (cx - w * 0.47, y + h * 0.80), (cx - w * 0.50, y + h * 0.62),
                (x - w * 0.95, y + h * 0.50)]
        pivot = (cx, chin - h * 0.04)

if not segd:
    hm = Image.new("L", (W, H), 0); ImageDraw.Draw(hm).polygon(poly, fill=255)
    hm = np.array(hm.filter(ImageFilter.GaussianBlur(5 if a.neck else 2))) / 255.0
    pxs = [p[0] for p in poly]
head_a, body_a = alpha * hm, alpha * (1 - hm)
nw = (max(pxs) - min(pxs)) * 0.55 if not segd else 0   # collar box around the neck (--neck only)
cm = Image.new("L", (W, H), 0)
ImageDraw.Draw(cm).rectangle((pivot[0] - nw * 0.9, pivot[1] - nw * 0.42, pivot[0] + nw * 0.9, pivot[1] + nw * 0.55), fill=255)
collar_a = body_a * (np.array(cm.filter(ImageFilter.GaussianBlur(14))) / 255.0) * (1.0 if a.neck else 0.0)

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
