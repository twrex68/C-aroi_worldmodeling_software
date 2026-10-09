"""Scratch renderer (2026-09-25): a window of native heights resampled to PHYSICAL proportions (square km pixels; each
native row's E-W step is its own), with the review tint and fixed light. Used for the working review of prototypes.

    python render_phys.py <heights.npy> <slug> <partition> <y0> <x0> <km_per_px> <out.png> [--crop y0 x0 h w] [--label TEXT]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G

RF = Path(__file__).resolve().parents[3] / "intermediates/rf1"


def tint_shade(z, water, px_km, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64) * exag, px_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = np.clip((np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    x = np.clip(z / 3000.0, 0, 1)
    r = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [70, 110, 160, 200, 185, 235, 255])
    g = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [130, 160, 180, 180, 150, 225, 255])
    b = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [80, 90, 110, 120, 125, 220, 255])
    rgb = np.stack([r, g, b], -1) * (0.45 + 0.75 * s[..., None])
    rgb[water] = (120, 160, 205)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def phys(zn, water, slug, y0, x0, kmpx):
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    H, W = zn.shape
    rows = np.arange(H) + y0
    lat = c0 + cy * rows + cx * (x0 + W / 2.0)
    g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat[:, None])
    sy = float(np.median(np.hypot(g["gyy"], g["gxy"])))
    sx = np.hypot(np.asarray(g["gyx"], np.float64), np.asarray(g["gxx"], np.float64))[:, 0]
    Ho = int(H * sy / kmpx)
    Wo = int(W * float(sx.max()) / kmpx)
    yo = (np.arange(Ho) + 0.5) * kmpx / sy - 0.5
    sxr = np.interp(yo, np.arange(H), sx)
    xo = (np.arange(Wo)[None, :] - Wo / 2.0 + 0.5) * kmpx / sxr[:, None] + W / 2.0 - 0.5
    yy = np.broadcast_to(yo[:, None], xo.shape)
    inside = (xo >= 0) & (xo <= W - 1)
    zp = ndimage.map_coordinates(zn.astype(np.float64), [yy, xo], order=1, mode="nearest")
    wp = ndimage.map_coordinates(water.astype(np.float32), [yy, xo], order=0, mode="nearest") > 0.5
    return zp, wp, inside


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("heights"); ap.add_argument("slug"); ap.add_argument("partition")
    ap.add_argument("y0", type=int); ap.add_argument("x0", type=int); ap.add_argument("kmpx", type=float); ap.add_argument("out")
    ap.add_argument("--crop", nargs=4, type=int, default=None)
    ap.add_argument("--label", default="")
    ap.add_argument("--exag", type=float, default=1.0)
    a = ap.parse_args()
    z = np.load(a.heights, mmap_mode="r")
    y0, x0 = a.y0, a.x0
    if a.crop:
        cy0, cx0, ch, cw = a.crop
        zn = np.asarray(z[cy0 - y0:cy0 - y0 + ch, cx0 - x0:cx0 - x0 + cw], np.float64); y0, x0 = cy0, cx0
    else:
        zn = np.asarray(z, np.float64)
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    H, W = zn.shape
    cl = P["cls"][y0:y0 + H, x0:x0 + W]; lid = P["lake_id"][y0:y0 + H, x0:x0 + W]
    water = np.isin(cl, (0, 1, 2)) | (lid > 0)
    zp, wp, inside = phys(zn, water, a.slug, y0, x0, a.kmpx)
    im = tint_shade(zp, wp, a.kmpx, a.exag)
    im[~inside] = (230, 230, 230)
    pim = Image.fromarray(im)
    if a.label:
        ImageDraw.Draw(pim).text((6, 6), a.label, fill=(0, 0, 0))
    pim.save(a.out)
    print(a.out, im.shape)


if __name__ == "__main__":
    main()
