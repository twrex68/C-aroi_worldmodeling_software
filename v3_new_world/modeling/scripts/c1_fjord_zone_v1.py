#!/usr/bin/env python3
"""
c1_fjord_zone_v1.py -- R90-3 (ADQ-94 confirmed; R89-2): Kethara's northern fjord coast as data. "The whole northern
feathered area is fjord coast, more extreme and dramatic in the centre where there is lots of terrain indication,
tapering out to the east and west."

    python c1_fjord_zone_v1.py --slug kethara --y-max 1500 --x-range 2600 6200 --band-km 200 --out <new dir>

Zone = land within BAND km of the indented northern sea (sea pixels with y < y-max and x in x-range), trimmed 60 km
beyond the x-range. Intensity = 0.2 + 0.8 x exp(-((x - xc) / (half / 1.4))^2) x (1 - d / BAND)^0.5, where xc = the
centroid of the drawn terrain stamps (lone + hill classes) in the zone, weighted by their 80-km density. Computed on a
q = 4 subsample (the delineation the author confirmed). Outputs zone.npz (zone, intensity, q) and a plate.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
Q = 4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="kethara")
    ap.add_argument("--y-max", type=int, default=1500)
    ap.add_argument("--x-range", nargs=2, type=int, default=[2600, 6200])
    ap.add_argument("--band-km", type=float, default=200.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    slug = a.slug
    pd = RF / (f"partition_20260924_v17d_{slug}" if (RF / f"partition_20260924_v17d_{slug}").exists() else f"partition_20260924_v17b_{slug}")
    C = np.load(pd / f"{slug}_partition.npz")["cls"]
    cls = C[::Q, ::Q]
    dy, dx = SG.sheet_geom(slug).mean_step_km(); px = Q * np.mean([dy, dx])
    sea = np.isin(cls, (0, 1)); land = ~sea
    x0, x1, y1 = a.x_range[0] // Q, a.x_range[1] // Q, a.y_max // Q
    nsea = np.zeros_like(sea); nsea[:y1, x0:x1] = sea[:y1, x0:x1]
    d = ndimage.distance_transform_edt(~nsea) * px
    zone = land & (d <= a.band_km)
    trim = int(60 / px); zone[:, :max(0, x0 - trim)] = False; zone[:, x1 + trim:] = False
    stamps = np.isin(C, (5, 6))[::Q, ::Q].astype(np.float32); dens = ndimage.gaussian_filter(stamps, 80 / px)
    ys, xs = np.nonzero(zone)
    xc = float(np.average(xs, weights=dens[zone] + 1e-6)); half = (xs.max() - xs.min()) / 2
    inten = np.exp(-((np.arange(sea.shape[1])[None, :] - xc) / (half / 1.4)) ** 2) * np.clip(1 - d / a.band_km, 0, 1) ** 0.5
    it = np.where(zone, 0.2 + 0.8 * inten, 0).astype(np.float32)
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{slug}_fjord_zone.npz", zone=zone, intensity=it, q=Q)
    rep = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()), authority="R89-2, R90-3",
               params=dict(y_max=a.y_max, x_range=a.x_range, band_km=a.band_km, q=Q, trim_km=60, stamp_density_km=80),
               zone_px_full=int(zone.sum() * Q * Q), zone_km2=round(float(zone.sum() * px * px)), centre_x_full=int(xc * Q))
    (out / "fjord_zone.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    cut = int(1900 / Q); z_ = zone[:cut]; i_ = it[:cut]; s_ = sea[:cut]
    A = np.full(z_.shape + (3,), 235, np.uint8); A[s_] = (196, 214, 228); A[~s_] = (200, 205, 185); A[z_] = (40, 170, 170)
    B = A.copy(); v = i_[z_]; B[z_] = np.stack([255 * v, 60 + 0 * v, 255 * (1 - v)], -1).astype(np.uint8)
    Image.fromarray(np.concatenate([A, np.full((A.shape[0], 10, 3), 255, np.uint8), B], 1)).save(out / f"{slug}_fjord_zone_plate.png")
    print(json.dumps(rep))


if __name__ == "__main__":
    main()
