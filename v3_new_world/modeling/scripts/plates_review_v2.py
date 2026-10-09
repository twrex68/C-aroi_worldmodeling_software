#!/usr/bin/env python3
"""
plates_review_v2.py (2026-09-29, agent_J) -- v1 with the sheet geometry through cearoi_s12_sheet_geom_v1 (each crop's cell
lengths from the adapter's point frame), so Polnaria (the azeq sheet) runs; the ten sheets == v1 bit-exact.

plates_review_v1.py -- side-by-side REVIEW plates for the S12 build (R93-R99): each build crop beside its reference at a
comparable scale, rendered two ways -- native pixels (as the sheets are drawn) and resampled to PHYSICAL proportions
(isotropic km; at high latitude the native cell is up to 2.4:1 and native renders squash features N-S).

    python plates_review_v1.py --slug lp --heights <npy> [--origin Y0 X0] --out <new dir> --title "..." \
        --crop "name|y|x|size_px|ref" [--crop ...]
ref:  etopo:<window>            the ETOPO 2022 window (rf1/etopo2022_windows_20260924_v1) at the build's km/px, same light
      img:<file>:<x0>:<y0>:<w>:<h>   a crop of a reference image (Review/3rd party Reference images/topography and
                                  bathymetry), shown at its own scale
      none
Fixed light (315/45), the same hypsometric tint for build and ETOPO references, no per-image stretch, north up.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v2: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFDIR = PROJECT / "Review/3rd party Reference images/topography and bathymetry"
F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
F16 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
T = 460


def tint_shade(z, water, dy_km, dx_km):
    gy, gx = np.gradient(z.astype(np.float64), dy_km * 1000.0, dx_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = np.clip((np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    x = np.clip(z / 3000.0, 0, 1)
    r = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [70, 110, 160, 200, 185, 235, 255])
    g = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [130, 160, 180, 180, 150, 225, 255])
    b = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [80, 90, 110, 120, 125, 220, 255])
    rgb = np.stack([r, g, b], -1) * (0.45 + 0.75 * s[..., None])
    rgb[water] = (120, 160, 205)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def fit(im, size=T):
    pim = Image.fromarray(im) if isinstance(im, np.ndarray) else im
    pim = pim.convert("RGB")
    w, h = pim.size
    sc = size / max(w, h)
    pim = pim.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BILINEAR)
    bg = Image.new("RGB", (size, size), (215, 215, 215)); bg.paste(pim, ((size - pim.size[0]) // 2, (size - pim.size[1]) // 2))
    return bg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--origin", nargs=2, type=int, default=[0, 0])
    ap.add_argument("--partition", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--crop", action="append", default=[])
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    z = np.load(a.heights, mmap_mode="r")
    y0w, x0w = a.origin
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    nt = SGEO.sheet_geom(a.slug, *P["cls"].shape)     # v2: the adapter (the ten sheets: v1's NativeTransform arithmetic; Polnaria: azeq)
    rows = []
    for spec in a.crop:
        name, ys, xs, ss, ref = spec.split("|")
        y, x, s = int(ys), int(xs), int(ss)
        yy0, xx0 = max(0, y - s // 2), max(0, x - s // 2)
        zc = np.asarray(z[yy0:yy0 + s, xx0:xx0 + s], np.float64)
        cl = P["cls"][yy0 + y0w:yy0 + y0w + zc.shape[0], xx0 + x0w:xx0 + x0w + zc.shape[1]]
        lid = P["lake_id"][yy0 + y0w:yy0 + y0w + zc.shape[0], xx0 + x0w:xx0 + x0w + zc.shape[1]]
        wat = np.isin(cl, (0, 1, 2)) | (lid > 0)
        g = nt.geom_point(yy0 + y0w + zc.shape[0] / 2, xx0 + x0w + zc.shape[1] / 2)     # v2: the adapter's 1 x 1 frame at the crop centre
        gyy = float(np.hypot(np.asarray(g["gyy"]).ravel()[0], np.asarray(g["gxy"]).ravel()[0]))
        gxx = float(np.hypot(np.asarray(g["gyx"]).ravel()[0], np.asarray(g["gxx"]).ravel()[0]))
        native = tint_shade(zc, wat, gyy, gxx)
        # physical: resample rows so one pixel = gxx km both ways
        fy = gyy / gxx
        zp = ndimage.zoom(zc, (fy, 1.0), order=1)
        wp = ndimage.zoom(wat.astype(np.uint8), (fy, 1.0), order=0).astype(bool)
        phys = tint_shade(zp, wp, gxx, gxx)
        span_km = (zc.shape[1] * gxx, zc.shape[0] * gyy)
        refim, reflab = None, "no reference"
        if ref.startswith("etopo:"):
            e = np.load(RF / "etopo2022_windows_20260924_v1" / f"{ref.split(':', 1)[1]}.npz")
            ez = DA.resample(e["z"].astype(np.float64), float(np.mean(e["lat"])), gxx)
            n_ = min(ez.shape[0], ez.shape[1], int(max(span_km) / gxx))
            oy, ox = max(0, (ez.shape[0] - n_) // 2), max(0, (ez.shape[1] - n_) // 2)
            ezc = ez[oy:oy + n_, ox:ox + n_]
            refim = tint_shade(np.maximum(ezc, 0.0), ezc <= 0.0, gxx, gxx)
            reflab = f"Earth {ref.split(':', 1)[1]} (ETOPO 2022), {gxx:.2f} km/px, same light/tint"
        elif ref.startswith("img:"):
            parts = ref.split(":")
            im = Image.open(REFDIR / parts[1]).convert("RGB")
            if len(parts) >= 6:
                x0i, y0i, wi, hi = (int(v) for v in parts[2:6])
                im = im.crop((x0i, y0i, x0i + wi, y0i + hi))
            refim = im; reflab = f"reference {parts[1]} (own scale)"
        rows.append((name, yy0 + y0w, xx0 + x0w, native, phys, refim, reflab, span_km, (gyy, gxx)))
    ncol = 3
    cv = Image.new("RGB", (ncol * (T + 10) + 10, 50 + len(rows) * (T + 34)), (245, 245, 245)); d = ImageDraw.Draw(cv)
    d.text((10, 10), a.title or f"review {a.slug}", font=F16, fill=(10, 10, 10))
    for i, (name, gy0, gx0, nat, phy, refim, reflab, span, (gyy, gxx)) in enumerate(rows):
        yb = 50 + i * (T + 34)
        d.text((10, yb), f"{name}: native y{gy0} x{gx0} ({span[0]:.0f} x {span[1]:.0f} km; cell {gxx:.2f} x {gyy:.2f} km)", font=F13, fill=(10, 10, 10))
        d.text((10 + (T + 10), yb), "same, physical proportions (isotropic km)", font=F13, fill=(10, 10, 10))
        d.text((10 + 2 * (T + 10), yb), reflab, font=F13, fill=(10, 10, 10))
        cv.paste(fit(nat), (10, yb + 18)); cv.paste(fit(phy), (10 + T + 10, yb + 18))
        if refim is not None:
            cv.paste(fit(refim), (10 + 2 * (T + 10), yb + 18))
    out.mkdir(parents=True)
    cv.save(out / f"{a.slug}_review.png")
    (out / "review.json").write_text(json.dumps(dict(slug=a.slug, heights=a.heights, crops=a.crop, title=a.title), indent=1), encoding="utf-8")
    print(out / f"{a.slug}_review.png")


if __name__ == "__main__":
    main()
