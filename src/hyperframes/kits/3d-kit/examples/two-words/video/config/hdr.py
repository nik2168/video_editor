# HDR-crisp grade for the two-words thumbnail: shadows up, highlights held, local contrast, vibrance, sharpen. PIL + numpy + scipy.
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter
src, out = sys.argv[1], sys.argv[2]
SAT = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0   # extra global saturation (thumbnail v2: 1.35)
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
L = im @ np.array([0.2126, 0.7152, 0.0722], np.float32)
base = gaussian_filter(L, 22)                       # large-scale light
det = L - base                                      # local detail
base2 = base + 0.22 * (0.5 - base) * (base < 0.5) + 0.12 * (0.62 - base) * (base > 0.62)   # lift shadows, pull highlights (tone-map)
L2 = np.clip(base2 + 1.35 * det, 0, 1)              # local contrast ("HDR")
L2 = L2 + 0.10 * (L2 - 0.5) * (1 - np.abs(2 * L2 - 1))          # gentle S-curve in the mids
k = np.clip(L / 0.2, 0, 1)[..., None]   # bright: scale (keeps colour); dark: add the brightness change (a ratio blew near-black blue tints up)
rgb = k * im * (L2 / np.maximum(L, 1e-4))[..., None] + (1 - k) * (im + (L2 - L)[..., None])
m = rgb.mean(-1, keepdims=True); sat = np.abs(rgb - m).max(-1, keepdims=True)
lw = np.clip((L2[..., None] - 0.08) / 0.25, 0, 1)   # shadows stay neutral: boosting near-black near-greys turns hair/jeans purple
rgb = m + (rgb - m) * (1 + 0.35 * lw * (1 - np.clip(sat * 3, 0, 1)))  # vibrance: muted colours up, saturated ones kept
m = rgb.mean(-1, keepdims=True); rgb = m + (rgb - m) * (1 + (SAT - 1) * lw)
rgb = np.clip(rgb, 0, 1)
img = Image.fromarray((rgb * 255 + 0.5).astype(np.uint8))
img = img.filter(ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2))
img.save(out); print(out)
