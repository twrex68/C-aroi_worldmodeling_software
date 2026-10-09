#!/usr/bin/env python3
"""
c1_author_circles_extract_v1.py -- R90-5: turn the author's red circles drawn on an atlas plate into candidate range
clusters, in the lone-cluster candidates format (so l3_range_promote_v1 can promote them).

    python c1_author_circles_extract_v1.py --slug kal_ushar --image <plate png> --header-px 64 --scale 6 --out <new dir>

Red strokes (R > 190, G < 80, B < 80) are labelled (8-connected, after a 2-px dilation to join pen gaps); each stroke's
CONVEX HULL, filled, is its circle (robust to strokes left open). Circle i -> plate coordinates -> native
(y = (py - header) x scale, x = px x scale). Membership is R7's rule: a lone-stamp component belongs to the circle if
>= 60% of its pixels fall inside. Outputs <slug>_lone_clusters.npz (label = circle id on member stamp pixels),
candidates.json (C01.. by circle, left-to-right / top-to-bottom), and a plate of the circles and their member stamps.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--header-px", type=int, default=64)
    ap.add_argument("--scale", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    im = np.asarray(Image.open(a.image).convert("RGB")).astype(int)
    red = (im[..., 0] > 190) & (im[..., 1] < 80) & (im[..., 2] < 80)
    red[: a.header_px] = False
    lab, n = ndimage.label(ndimage.binary_dilation(red, iterations=2), np.ones((3, 3), bool))
    slug = a.slug
    pd = RF / (f"partition_20260924_v17d_{slug}" if (RF / f"partition_20260924_v17d_{slug}").exists() else f"partition_20260924_v17b_{slug}")
    P = np.load(pd / f"{slug}_partition.npz"); cls, lid = P["cls"], P["lake_id"]
    z = np.load(pd / f"{slug}_elev_feathered.npy")
    H, W = cls.shape
    g = SG.sheet_geom(slug); dy, dx = g.mean_step_km()
    circles = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero((lab == i) & red)
        if ys.size < 40:
            continue
        pts = np.c_[xs, ys]
        hull = pts[ConvexHull(pts).vertices]
        poly = [((x) * a.scale, (y - a.header_px) * a.scale) for x, y in hull]
        mk = Image.new("L", (W, H), 0); ImageDraw.Draw(mk).polygon(poly, fill=1)
        circles.append((float(ys.mean()), float(xs.mean()), np.asarray(mk, bool), poly))
    circles.sort(key=lambda c: (round(c[0] / 60), c[1]))
    lone_lab, nl = ndimage.label(cls == 5, np.ones((3, 3), bool))
    sizes = np.bincount(lone_lab.ravel(), minlength=nl + 1)
    out_lab = np.zeros((H, W), np.int32)
    groups = []
    for j, (_, _, mk, poly) in enumerate(circles, start=1):
        inside = np.bincount(lone_lab[mk], minlength=nl + 1)
        member = np.flatnonzero((inside >= 0.6 * np.maximum(sizes, 1)) & (np.arange(nl + 1) > 0))
        mm = np.isin(lone_lab, member)
        out_lab[mm] = j
        ys, xs = np.nonzero(mm)
        la, lo = g.latlon(np.array([ys.mean()]), np.array([xs.mean()])) if ys.size else (np.array([np.nan]), np.array([np.nan]))
        groups.append(dict(cand=f"C{j:02d}", label=j, px=int(mm.sum()), stamps_components=int(member.size),
                           centroid_yx=[int(ys.mean()), int(xs.mean())] if ys.size else None,
                           lat=round(float(la[0]), 2), lon=round(float(lo[0]), 2),
                           extent_km=[round(float(np.ptp(ys)) * dy), round(float(np.ptp(xs)) * dx)] if ys.size else None,
                           circle_polygon_native=[[round(x), round(y)] for x, y in poly]))
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{slug}_lone_clusters.npz", label=out_lab)
    (out / "candidates.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), authority="R90-5",
                                                         source_image=str(a.image), rule="R7: >= 60% of a stamp inside the circle",
                                                         sheets={slug: dict(groups=groups)}), indent=1), encoding="utf-8")
    f = a.scale
    s = (slice(0, H, f), slice(0, W, f))
    img = RD.render(z[s], float(np.mean([dy, dx])) * f, cls[s], lid[s]).astype(np.float64) * 0.55 + 0.45 * 235
    pal = [(200, 40, 40), (40, 120, 200), (40, 160, 60), (200, 140, 20), (140, 40, 160), (40, 160, 160)]
    for j in range(1, len(circles) + 1):
        m = (out_lab == j)[s]; img[m] = img[m] * 0.3 + np.array(pal[(j - 1) % len(pal)]) * 0.7
    pim = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(pim)
    for j, (_, _, _, poly) in enumerate(circles, start=1):
        d.line([(x / f, y / f) for x, y in poly] + [(poly[0][0] / f, poly[0][1] / f)], fill=(255, 0, 0), width=2)
        gy = groups[j - 1]["centroid_yx"]
        if gy:
            d.text((gy[1] / f + 6, gy[0] / f), f"C{j:02d}", fill=(0, 0, 0))
    pim.save(out / f"{slug}_author_circles_plate.png")
    for gr in groups:
        print(gr["cand"], gr["px"], "px,", gr["stamps_components"], "stamps, lat", gr["lat"], "lon", gr["lon"], "extent km", gr["extent_km"])


if __name__ == "__main__":
    main()
