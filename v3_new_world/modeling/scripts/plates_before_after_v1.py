#!/usr/bin/env python3
"""
plates_before_after_v1.py -- the S12 critical review's BEFORE / AFTER plate: the same sites of two final surfaces side by
side at physical proportions (isotropic km at each crop's coarse axis, the review tint and fixed light, no exaggeration),
with the texture coherence of rough ground printed on each panel (the ETOPO ranges at the same spacing: 0.27-0.37).

    python plates_before_after_v1.py --slug ela_tarem --partition <partition gen> --before <heights.npy> --after <heights.npy>
        --label-before "v2 (chain N4)" --label-after "v3 (chain P)" --site "name|y|x|size" ... --out <new dir> [--pub-dir S12_sheet_build_v3]
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_erosion_v6 as E5  # noqa: E402
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402

PROJECT = HERE.parents[2]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output"
HP_KM, WIN_KM, REL_KM, REL_MIN = 6.0, 8.0, 10.0, 400.0


def tint_shade(z, water, px_km):
    gy, gx = np.gradient(z.astype(np.float64), px_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = np.clip((np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    x = np.clip(z / 3000.0, 0, 1)
    r = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [70, 110, 160, 200, 185, 235, 255])
    g = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [130, 160, 180, 180, 150, 225, 255])
    b = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [80, 90, 110, 120, 125, 220, 255])
    rgb = np.stack([r, g, b], -1) * (0.45 + 0.75 * s[..., None])
    rgb[water] = (120, 160, 205)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def coherence(zi, s):
    hp = zi - ndimage.gaussian_filter(zi, HP_KM / s)
    gy, gx = np.gradient(hp)
    w = WIN_KM / s
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(jxx + jyy, 1e-9)
    n = max(3, int(round(REL_KM / s)))
    rel = ndimage.maximum_filter(zi, n) - ndimage.minimum_filter(zi, n)
    m = (zi > 0) & (rel >= REL_MIN)
    b = max(3, int(round(WIN_KM / s))); m[:b] = m[-b:] = False; m[:, :b] = m[:, -b:] = False
    return (round(float(np.median(coh[m])), 3), round(float(m.mean()), 3)) if m.sum() > 200 else (None, round(float(m.mean()), 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    ap.add_argument("--label-before", default="before")
    ap.add_argument("--label-after", default="after")
    ap.add_argument("--site", action="append", required=True, help="name|y|x|size (native centre, crop size px)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pub-dir", default=None)
    ap.add_argument("--title", default="")
    ap.add_argument("--name", default=None, help="output file stem (default <slug>_before_after)")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    zb = np.load(a.before, mmap_mode="r"); za = np.load(a.after, mmap_mode="r")
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    cls = P["cls"]; lid = P["lake_id"]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{a.slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    rows, rep = [], []
    for spec in a.site:
        name, yc, xc, size = spec.split("|"); yc, xc, size = int(yc), int(xc), int(size)
        H0, W0 = zb.shape
        y0 = int(np.clip(yc - size // 2, 0, H0 - size)); x0 = int(np.clip(xc - size // 2, 0, W0 - size))
        sl = (slice(y0, y0 + size), slice(x0, x0 + size))
        lat = c0 + np.add.outer(cy * np.arange(y0, y0 + size, dtype=np.float64), cx * np.arange(x0, x0 + size, dtype=np.float64))
        g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
        gxx, gyy = float(np.asarray(g["gxx"]).mean()), float(np.asarray(g["gyy"]).mean())
        s = max(gxx, gyy)
        water = np.isin(cls[sl], (0, 1, 2)) | (lid[sl] > 0)
        panels, row_rep = [], dict(site=name, y=yc, x=x0 + size // 2, size=size, km_px=[round(gxx, 3), round(gyy, 3)])
        for lab, zz in ((a.label_before, zb), (a.label_after, za)):
            zc = np.asarray(zz[sl], np.float64)
            f = (gyy / s, gxx / s)
            sig = (max(0.0, 0.5 * s / gyy - 0.25), max(0.0, 0.5 * s / gxx - 0.25))
            zi = ndimage.zoom(ndimage.gaussian_filter(zc, sig) if max(sig) > 0 else zc, f, order=1)
            wi = ndimage.zoom(water.astype(np.float32), f, order=0) > 0.5
            coh, rough = coherence(zi, s)
            im = Image.fromarray(tint_shade(zi, wi, s))
            txt = f"{lab}: {name}" + (f"  coherence {coh} (rough {rough:.0%})" if coh is not None else "")
            d = ImageDraw.Draw(im); d.rectangle((0, 0, 6 * len(txt) + 8, 14), fill=(255, 255, 255)); d.text((3, 2), txt, fill=(0, 0, 0))
            panels.append(np.asarray(im))
            row_rep[lab] = dict(coherence_p50=coh, rough_share=rough, max_m=round(float(zc[~water].max()), 1) if (~water).any() else None)
        h = max(p.shape[0] for p in panels); w = sum(p.shape[1] for p in panels) + 8
        row = np.full((h, w, 3), 245, np.uint8); x = 0
        for p in panels:
            row[:p.shape[0], x:x + p.shape[1]] = p; x += p.shape[1] + 8
        rows.append(row); rep.append(row_rep)
    W = max(r.shape[1] for r in rows); Hs = sum(r.shape[0] for r in rows) + 8 * len(rows) + 28
    cv = np.full((Hs, W, 3), 245, np.uint8); y = 28
    for r in rows:
        cv[y:y + r.shape[0], :r.shape[1]] = r; y += r.shape[0] + 8
    im = Image.fromarray(cv); d = ImageDraw.Draw(im)
    d.text((6, 8), a.title or f"{a.slug}: {a.label_before} | {a.label_after} -- physical proportions at each crop's coarse axis, fixed light, no exaggeration", fill=(0, 0, 0))
    out.mkdir(parents=True)
    fn = out / f"{a.name or (a.slug + '_before_after')}.png"
    im.save(fn)
    (out / "before_after.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), slug=a.slug,
                                                              before=a.before, after=a.after, labels=[a.label_before, a.label_after],
                                                              sites=rep, earth_coherence_band=[0.27, 0.37]), indent=1), encoding="utf-8")
    if a.pub_dir:
        pd = PUB / a.pub_dir; pd.mkdir(parents=True, exist_ok=True)
        im.save(pd / fn.name)
    print("wrote", fn)


if __name__ == "__main__":
    main()
