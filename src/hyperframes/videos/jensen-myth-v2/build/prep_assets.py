"""One-off asset prep for jensen-myth-v2 (re-runnable, deterministic).

    ../../../../.venv/bin/python build/prep_assets.py      (from the project root)

- bobblehead rig from the full-res cutout: body.png (head erased), head.png (head + neck cut along the
  inside of the jacket collar), collar.png (jacket around the neck, drawn ABOVE the head so an enlarged,
  wobbling neck tucks behind it) + rig.json with the neck pivot in output pixels
- velvet.jpg  maroon velvet wall (mottle + fine pile grain + vignette)
- grain.png   tileable film grain overlay
- plank.jpg   one walnut-graded board for the hanging sign
"""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = "../../../../input/jensen-myth/src-img"
OUT = "assets/img"
rng = np.random.default_rng(7)

# ---------- bobblehead rig ----------
cut = Image.open(f"{SRC}/j008_full_cut.png").convert("RGBA")
W, H = cut.size
# head + neck polygon (source px): above the jacket, inside both collars, down to the t-shirt neckline
HEAD = [(700, 1000), (2900, 1000), (2900, 2380), (2172, 2410), (2124, 2670), (2030, 2868), (1800, 2905),
        (1570, 2868), (1470, 2720), (1372, 2420), (700, 2380)]
hm = Image.new("L", (W, H), 0)
ImageDraw.Draw(hm).polygon(HEAD, fill=255)
hm = hm.filter(ImageFilter.GaussianBlur(5))
alpha = np.array(cut)[..., 3].astype(np.float32)
head_a = alpha * (np.array(hm) / 255.0)
body_a = alpha * (1 - np.array(hm) / 255.0)
# collar: the jacket in a box around the neck, minus the head - drawn on top of the head
cm = Image.new("L", (W, H), 0)
ImageDraw.Draw(cm).rectangle((1180, 2360, 2420, 3200), fill=255)
cm = np.array(cm.filter(ImageFilter.GaussianBlur(14))) / 255.0
collar_a = body_a * cm

rgb = np.array(cut)[..., :3]
def save(a, name, box):
    im = Image.fromarray(np.dstack([rgb, np.clip(a, 0, 255).astype(np.uint8)]), "RGBA").crop(box)
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    im.save(f"{OUT}/{name}.png", optimize=True)
    return im.size
BODY_BOX = (400, 1100, 3760, 5184)            # whole figure, same frame for body + collar
HEAD_BOX = (1000, 1120, 2600, 2960)
bw, bh = save(body_a, "body", BODY_BOX)
save(collar_a, "collar", BODY_BOX)
hw, hh = save(head_a, "head", HEAD_BOX)
pivot_src = (1800, 2860)                       # base of the neck, where a bobble rotates
rig = {"body": [bw, bh], "head": [hw, hh],
       "head_at": [(HEAD_BOX[0] - BODY_BOX[0]) / 2, (HEAD_BOX[1] - BODY_BOX[1]) / 2],   # head box in body px
       "pivot_in_head": [(pivot_src[0] - HEAD_BOX[0]) / 2, (pivot_src[1] - HEAD_BOX[1]) / 2]}
json.dump(rig, open(f"{OUT}/rig.json", "w"), indent=1)
print("rig", rig)

# ---------- velvet wall ----------
def blur_noise(h, w, sigma):
    n = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
    n = np.array(n).astype(np.float32) / 255.0
    return (n - n.mean()) / (n.std() + 1e-6)
VH, VW = 2400, 1400
mott = 0.55 * blur_noise(VH, VW, 60) + 0.35 * blur_noise(VH, VW, 18)
pile = blur_noise(VH, VW, 0.8)
yy, xx = np.mgrid[0:VH, 0:VW]
vig = 1 - 0.55 * (((xx - VW / 2) / (VW * 0.62)) ** 2 + ((yy - VH * 0.46) / (VH * 0.6)) ** 2)
lum = np.clip(0.62 + 0.10 * mott + 0.05 * pile, 0, 1) * np.clip(vig, 0.25, 1)
base = np.array([128, 22, 38], np.float32)       # deep crimson
img = np.clip(base[None, None] * lum[..., None] * 1.25, 0, 255).astype(np.uint8)
Image.fromarray(img).save(f"{OUT}/velvet.jpg", quality=92)

# ---------- film grain tile ----------
g = blur_noise(512, 512, 0.6)
ga = np.clip(128 + g * 42, 0, 255).astype(np.uint8)
Image.fromarray(np.dstack([ga, ga, ga, np.full_like(ga, 255)]), "RGBA").save(f"{OUT}/grain.png")

# ---------- walnut plank ----------
wood = Image.open(f"{SRC}/wood.jpg").convert("RGB")
board = wood.crop((0, 390, 1920, 690)).resize((1600, 250), Image.LANCZOS)
b = np.array(board).astype(np.float32) / 255.0
lumw = b.mean(2)
lumw = (lumw - lumw.min()) / (lumw.max() - lumw.min())
dark, light = np.array([52, 26, 12], np.float32), np.array([168, 98, 52], np.float32)
wal = dark[None, None] + (light - dark)[None, None] * (lumw[..., None] ** 1.3)
Image.fromarray(np.clip(wal, 0, 255).astype(np.uint8)).save(f"{OUT}/plank.jpg", quality=92)
print("done")
