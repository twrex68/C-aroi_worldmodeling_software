#!/usr/bin/env python3
"""
c1_l8_carrand_locator_v1.py -- ADQ-48 locator plate for the author to MARK the Carrand falls outlet.

LP sheet (heights v15) in the house relief at 1/4 scale, lakes blue (Carrand system = lake 1 darker),
a labelled 5-degree lat/lon graticule, the old canon falls box (41.5-44.3 N, 51.9-53.1 E) outlined, and
the Carrand's natural lowest spill (62.5 N 73.4 E, saddle 88 m) circled. Nothing is decided by this
plate. Writes rf1/l8_carrand_locator_20260923_v1/lp_carrand_falls_locator.png (+ Review copy).
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import cearoi_native_geom_v1 as G
import cearoi_render_v1 as RD

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "l8_carrand_locator_20260923_v1"
PUB = PROJECT / "Review/overlays and ai output"
F = 4
SPILL_YX = (1561, 4561)


def main():
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    OUT.mkdir()
    nt = G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
    P = np.load(RF / "partition_20260920_v3/lp_partition.npz")
    cls, lake = P["cls"], P["lake_id"]
    z = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy")
    H, W = z.shape
    h, w = H // F, W // F
    zs = z[:h * F, :w * F].reshape(h, F, w, F).mean((1, 3))
    cs = cls[:h * F, :w * F].reshape(h, F, w, F).min((1, 3))
    ls = lake[:h * F, :w * F].reshape(h, F, w, F).max((1, 3))
    dy, dx = nt.mean_step_km()
    img = RD.render(zs, (dy + dx) / 2 * F, cls=cs).astype(np.float64)
    img[ls > 0] = RD.LAKE
    img[ls == 1] = (70, 130, 200)
    yy, xx = np.mgrid[0:h, 0:w]
    la, lo = nt.latlon(yy * F + F / 2, xx * F + F / 2)
    for step, fld in ((5.0, la), (5.0, lo)):
        m = np.abs(((fld + step / 2) % step) - step / 2) < 0.06
        img[m] = img[m] * 0.4 + np.array([60, 60, 60]) * 0.6
    box = (la >= 41.5) & (la <= 44.3) & (lo >= 51.9) & (lo <= 53.1)
    edge = box & ~(np.roll(box, 1, 0) & np.roll(box, -1, 0) & np.roll(box, 1, 1) & np.roll(box, -1, 1))
    img[edge] = (220, 30, 30)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    sy, sx = SPILL_YX[0] / F, SPILL_YX[1] / F
    for r in (10, 14):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 140, 0), width=3)
    d.text((sx + 18, sy - 8), "natural spill 62.5N 73.4E (88 m sill, ~9 km to sea)", fill=(20, 20, 20))
    by, bx = np.nonzero(box)
    if by.size:
        d.text((bx.max() + 6, by.min()), "old canon falls box 41.5-44.3N 51.9-53.1E (now 4.1-6.9 km mountains)", fill=(160, 0, 0))
    for lat_v in range(-10, 85, 5):
        m = np.abs(la[:, w // 2] - lat_v) < 0.3
        ys_ = np.nonzero(m)[0]
        if ys_.size:
            d.text((4, int(ys_[0])), f"{lat_v}N", fill=(30, 30, 30))
    for lon_v in range(0, 360, 5):
        m = np.abs(lo[h // 2, :] - lon_v) < 0.3
        xs_ = np.nonzero(m)[0]
        if xs_.size:
            d.text((int(xs_[0]), 4), f"{lon_v}E", fill=(30, 30, 30))
    d.text((10, h - 40), "ADQ-48: mark the Carrand falls outlet (lake 1 = dark blue). Graticule every 5 deg. Nothing decided here.",
           fill=(20, 20, 20))
    p = OUT / "lp_carrand_falls_locator.png"
    im.save(p)
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, PUB / "ADQ-48_lp_carrand_falls_locator.png")
    print(f"wrote {p.relative_to(PROJECT)} ({w}x{h}) and Review/overlays and ai output/ADQ-48_lp_carrand_falls_locator.png")


if __name__ == "__main__":
    main()
