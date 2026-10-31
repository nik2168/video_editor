"""Generated textures for explainatory-motion (the kit ships defaults in tex/; re-run to recolour or regrade).

    uv run -q --with pillow --with numpy python src/hyperframes/kits/explainatory-motion/textures.py --out <dir> [--velvet "#801628"] [--grain] [--plank wood.jpg]
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--velvet"); ap.add_argument("--grain", action="store_true"); ap.add_argument("--plank")
a = ap.parse_args()
rng = np.random.default_rng(7)

def blur_noise(h, w, sigma):
    n = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
    n = np.array(n).astype(np.float32) / 255.0
    return (n - n.mean()) / (n.std() + 1e-6)

if a.velvet:                     # mottle + fine pile + vignette in the given colour
    c = np.array([int(a.velvet.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    VH, VW = 2400, 1400
    mott = 0.55 * blur_noise(VH, VW, 60) + 0.35 * blur_noise(VH, VW, 18)
    pile = blur_noise(VH, VW, 0.8)
    yy, xx = np.mgrid[0:VH, 0:VW]
    vig = 1 - 0.55 * (((xx - VW / 2) / (VW * 0.62)) ** 2 + ((yy - VH * 0.46) / (VH * 0.6)) ** 2)
    lum = np.clip(0.62 + 0.10 * mott + 0.05 * pile, 0, 1) * np.clip(vig, 0.25, 1)
    Image.fromarray(np.clip(c[None, None] * lum[..., None] * 1.25, 0, 255).astype(np.uint8)).save(f"{a.out}/velvet.jpg", quality=92)
if a.grain:                      # tileable film grain overlay
    g = np.clip(128 + blur_noise(512, 512, 0.6) * 42, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([g, g, g, np.full_like(g, 255)]), "RGBA").save(f"{a.out}/grain.png")
if a.plank:                      # one board from a wood photo, graded walnut
    wood = Image.open(a.plank).convert("RGB")
    h = wood.height // 5
    board = wood.crop((0, h, wood.width, h * 2 + h // 2)).resize((1600, 250), Image.LANCZOS)
    lum = np.array(board).astype(np.float32).mean(2) / 255.0
    lum = (lum - lum.min()) / (lum.max() - lum.min() + 1e-6)
    dark, light = np.array([52, 26, 12], np.float32), np.array([168, 98, 52], np.float32)
    Image.fromarray(np.clip(dark + (light - dark) * lum[..., None] ** 1.3, 0, 255).astype(np.uint8)).save(f"{a.out}/plank.jpg", quality=92)
print("textures written to", a.out)
