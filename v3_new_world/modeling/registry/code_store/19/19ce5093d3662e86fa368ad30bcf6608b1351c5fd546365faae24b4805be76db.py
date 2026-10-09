#!/usr/bin/env python3
"""
c1_s13_basin_inventory_v1.py (the integrator, 2026-10-03; S13 plan, work package W1) -- the COMPLETE final-surface
depression inventory of one saved elevation array (Codex audit 2026-10-03 findings A5 / A7; R117-9).

It answers one question only: on this exact surface (sha256 recorded), what closed depressions remain, where, how
big, how deep, in which terrain class, and how do they compare with the producer's own basins raster?

    python c1_s13_basin_inventory_v1.py --slug ela_tarem --heights <npy> --partition <dir> [--basins <npy>] --out <dir>

Method (deliberately simple, so a checker can repeat it with other tools, e.g. ArcGIS Spatial Analyst Fill / Sink):
  1. seeds = ocean + fjord + lake cells of the frozen partition (classes 0 / 1 / 2, or lake_id > 0);
  2. zf = priority-flood epsilon fill from the seeds (cearoi_erosion_v5.fill_epsilon, the same kernel the integrity
     stage uses; eps 1e-4 m, no wrap);
  3. depth = zf - z on land; a depression cell has depth > --min-depth-m (default 0.5 m);
  4. components: 8-connected; per component the area (per-cell km2 from the sheet geometry adapter), max depth,
     volume, the sink cell, the class composition (mountain = range 4 / lone 5 / hill 6 / margin 11), and the overlap
     with the producer's basins raster (2 = sanctioned endorheic, 3 = unresolved) when given;
  5. the CSV lists every component with area >= --min-area-km2 (default 10); the JSON summary counts by thresholds.
Nothing is changed; the surface is read only. Memory: ~8 float64 arrays of the sheet (ET: ~2.6 GB).
"""
import argparse
import csv
import hashlib
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_erosion_v5 as E5
import cearoi_s12_sheet_geom_v3 as SGEO3

MTN_CLS = (4, 5, 6, 11)
CLS_NAME = {0: "ocean", 1: "fjord", 2: "lake", 3: "channel", 4: "range", 5: "lone", 6: "hill", 7: "pass_authored",
            8: "valley", 9: "pass_corridor", 10: "rift", 11: "margin", 12: "plain"}


def sha_file(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--partition", required=True, help="the partition generation directory")
    ap.add_argument("--basins", default=None, help="the producer's <slug>_integrity_basins.npy (optional)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-depth-m", type=float, default=0.5)
    ap.add_argument("--min-area-km2", type=float, default=10.0)
    ap.add_argument("--label", default="", help="free text recorded in the summary (e.g. 'F80 baseline c2')")
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)

    z = np.load(a.heights).astype(np.float64)
    H, W = z.shape
    part = np.load(Path(a.partition) / f"{a.slug}_partition.npz")
    cls = part["cls"]; lake_id = part["lake_id"]; land_final = part["land_final"]
    assert cls.shape == z.shape, (cls.shape, z.shape)
    seeds = np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    land = land_final & ~seeds

    # per-cell area from the sheet geometry adapter (chunked rows)
    geo = SGEO3.sheet_geom(a.slug, H, W)
    area = np.empty((H, W), np.float32)
    xs = np.arange(W, dtype=np.float64)
    for y0 in range(0, H, 256):
        y1 = min(H, y0 + 256)
        yy, xx = np.meshgrid(np.arange(y0, y1, dtype=np.float64), xs, indexing="ij")
        _, _, ar = geo.forward_cells(yy.ravel(), xx.ravel())
        area[y0:y1] = ar.reshape(y1 - y0, W)
    print(f"geometry: cell area km2 median {np.median(area[land]):.3f} (min {area[land].min():.3f}, max {area[land].max():.3f})", flush=True)

    zf = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(seeds), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    depth = np.where(land, zf - z, 0.0)
    dep = depth > a.min_depth_m
    print(f"fill done {time.time() - t0:.0f} s; depression cells {int(dep.sum())} of {int(land.sum())} land", flush=True)

    lab, n = ndimage.label(dep, np.ones((3, 3), bool))
    idx = np.arange(1, n + 1)
    ar = np.asarray(ndimage.sum(area, lab, idx), np.float64)
    mx = np.asarray(ndimage.maximum(depth, lab, idx), np.float64)
    vol = np.asarray(ndimage.sum(depth * area, lab, idx), np.float64) * 1e-3   # m * km2 -> km3
    pos = ndimage.maximum_position(depth, lab, idx)
    # class composition (area-weighted)
    comp = {}
    for c in (4, 5, 6, 11, 12, 8, 9, 7, 10, 3):
        comp[c] = np.asarray(ndimage.sum(np.where(cls == c, area, 0.0), lab, idx), np.float64)
    mtn_share = sum(comp[c] for c in MTN_CLS) / np.maximum(ar, 1e-9)
    bas2 = bas3 = None
    if a.basins:
        bas = np.load(a.basins)
        bas2 = np.asarray(ndimage.sum(np.where(bas == 2, area, 0.0), lab, idx), np.float64) / np.maximum(ar, 1e-9)
        bas3 = np.asarray(ndimage.sum(np.where(bas == 3, area, 0.0), lab, idx), np.float64) / np.maximum(ar, 1e-9)
    lat_s, lon_s, _ = geo.forward_cells(np.array([p[0] for p in pos], np.float64), np.array([p[1] for p in pos], np.float64)) if n else (np.zeros(0), np.zeros(0), None)

    keep = ar >= a.min_area_km2
    order = np.argsort(-vol)
    rows = []
    for j in order:
        if not keep[j]:
            continue
        r = dict(id=int(j + 1), sink_y=int(pos[j][0]), sink_x=int(pos[j][1]), lat=round(float(lat_s[j]), 3), lon=round(float(lon_s[j]), 3),
                 area_km2=round(float(ar[j]), 1), max_depth_m=round(float(mx[j]), 1), volume_km3=round(float(vol[j]), 3),
                 mountain_share=round(float(mtn_share[j]), 3),
                 kind=("mountain" if mtn_share[j] >= 0.5 else ("mixed" if mtn_share[j] >= 0.2 else "lowland")),
                 range_km2=round(float(comp[4][j]), 1), lone_km2=round(float(comp[5][j]), 1), hill_km2=round(float(comp[6][j]), 1),
                 margin_km2=round(float(comp[11][j]), 1), plain_km2=round(float(comp[12][j]), 1), valley_km2=round(float(comp[8][j]), 1),
                 corridor_km2=round(float(comp[9][j]), 1), rift_km2=round(float(comp[10][j]), 1))
        if bas2 is not None:
            r["producer_sanctioned_share"] = round(float(bas2[j]), 3)
            r["producer_unresolved_share"] = round(float(bas3[j]), 3)
            r["producer_label"] = ("sanctioned" if bas2[j] >= 0.5 else ("unresolved" if bas3[j] >= 0.5 else
                                   ("partial" if (bas2[j] + bas3[j]) > 0 else "unlabelled")))
        rows.append(r)
    with open(out / "basin_inventory.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["id"])
        w.writeheader(); w.writerows(rows)

    def count(mask):
        return dict(n=int(mask.sum()), area_km2=round(float(ar[mask].sum())), volume_km3=round(float(vol[mask].sum()), 1))
    big = ar >= 1000.0
    mtn = mtn_share >= 0.5
    summ = dict(producer="c1_s13_basin_inventory_v1", date=str(date.today()), slug=a.slug, label=a.label,
                heights=a.heights, heights_sha256=sha_file(a.heights), partition=Path(a.partition).name,
                basins=a.basins, shape=[H, W], params=dict(min_depth_m=a.min_depth_m, min_area_km2=a.min_area_km2, eps_m=1e-4, connectivity=8,
                                                         seeds="ocean+fjord+lake (cls 0/1/2 or lake_id>0)"),
                land_km2=round(float(area[land].sum())), depression_land_share=round(float(area[dep].sum() / max(area[land].sum(), 1e-9)), 6),
                components_total=int(n),
                all=count(np.ones(n, bool)), ge_1000km2=count(big), ge_1000km2_mountain=count(big & mtn),
                ge_1000km2_mixed=count(big & (mtn_share >= 0.2) & ~mtn), ge_1000km2_lowland=count(big & (mtn_share < 0.2)),
                ge_100km2=count(ar >= 100.0), deeper_than_100m=count(mx > 100.0), deeper_than_100m_and_ge_1000km2=count((mx > 100.0) & big),
                seconds=round(time.time() - t0, 1))
    if bas2 is not None:
        summ["producer_overlap"] = dict(
            ge_1000km2_labelled_sanctioned=int((big & (bas2 >= 0.5)).sum()), ge_1000km2_labelled_unresolved=int((big & (bas3 >= 0.5)).sum()),
            ge_1000km2_partial=int((big & ((bas2 + bas3) > 0) & (bas2 < 0.5) & (bas3 < 0.5)).sum()),
            ge_1000km2_unlabelled=int((big & ((bas2 + bas3) == 0)).sum()),
            producer_cells=dict(sanctioned=int((bas == 2).sum()), unresolved=int((bas == 3).sum())))
    (out / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    np.savez_compressed(out / f"{a.slug}_depression_labels.npz", labels=lab.astype(np.int32), depth_m=depth.astype(np.float32))
    print(json.dumps({k: v for k, v in summ.items() if k not in ("heights",)}, indent=1))


if __name__ == "__main__":
    main()
