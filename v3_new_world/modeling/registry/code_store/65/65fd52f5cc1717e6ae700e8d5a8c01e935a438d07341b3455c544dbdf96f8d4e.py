"""Agent M scratch: a before / after crop of a rebuilt island's Stage D surface (elevation tint + hillshade, a shared scale).
usage: python crop_plate.py <slug> <y0> <y1> <x0> <x1> <cand lem dir> <new lem dir> <out png> <title>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

slug = sys.argv[1]; y0, y1, x0, x1 = (int(v) for v in sys.argv[2:6])
A = np.load(Path(sys.argv[6]) / f"{slug}_lem.npy", mmap_mode="r")[y0:y1, x0:x1].astype(np.float64)
B = np.load(Path(sys.argv[7]) / f"{slug}_lem.npy", mmap_mode="r")[y0:y1, x0:x1].astype(np.float64)
lo, hi = 0.0, float(max(A.max(), B.max()))


def tint(z):
    t = np.clip((z - lo) / max(hi - lo, 1.0), 0, 1)
    stops = np.array([[70, 120, 70], [150, 170, 90], [200, 180, 120], [160, 120, 90], [240, 240, 240]], np.float64)
    i = np.minimum((t * 4).astype(int), 3); f = (t * 4 - i)[..., None]
    rgb = stops[i] * (1 - f) + stops[i + 1] * f
    gy, gx = np.gradient(z)
    hs = np.clip(0.6 + 0.4 * (-gx - gy) / np.sqrt(1 + gx ** 2 + gy ** 2) / 50.0 * 50.0 / 50.0, 0.3, 1.0)
    rgb = rgb * hs[..., None]
    rgb[z <= 0] = (90, 130, 190)
    return rgb.astype(np.uint8)


k = max(1, int(np.ceil(600 / max(A.shape))))
ia = Image.fromarray(tint(A)).resize((A.shape[1] * k, A.shape[0] * k), Image.NEAREST)
ib = Image.fromarray(tint(B)).resize((B.shape[1] * k, B.shape[0] * k), Image.NEAREST)
W = ia.width * 2 + 30; H = ia.height + 70
c = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(c)
c.paste(ia, (10, 50)); c.paste(ib, (20 + ia.width, 50))
d.text((10, 6), sys.argv[9], fill=(0, 0, 0))
d.text((10, 30), f"candidate: max {A.max():.0f} m, p95 {np.percentile(A[A > 0], 95):.0f} m", fill=(0, 0, 0))
d.text((20 + ia.width, 30), f"rebuild: max {B.max():.0f} m, p95 {np.percentile(B[B > 0], 95):.0f} m (shared tint 0..{hi:.0f} m)", fill=(0, 0, 0))
c.save(sys.argv[8])
print(sys.argv[8], c.size)
