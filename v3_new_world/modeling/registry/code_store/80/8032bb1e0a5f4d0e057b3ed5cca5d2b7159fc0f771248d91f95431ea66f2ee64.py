"""c1_sea_cliff_check_v1.py -- the rolled surfaces measured against the author's illiriac sea-cliff limit (2026-10-01, ADQ-145:
"Illiriac rocks should allow for a maximum of 1100m sea cliffs before crumbling occurs"). A MEASURE, recorded, not a fix
(R104-5: defects on the rolled sheets are recorded unless the author asks).

At 0.3-2.4 km cells a cliff is a step within one cell, so the measure is the coastal land cell's height above the water
beside it: every land cell with an 8-neighbour of sea (ocean / fjord: 0 m) or of a lake (its surface, the neighbour's
height). A drop above 1,100 m over one cell is reported with its mean slope over the cell step (atan(drop / step)): a
near-vertical face crumbles by the author's rule; a steep slope at the cell scale may still be a mountain flank meeting
the water (fjord walls, range fronts). Per sheet: coastal cells, cells above 1,100 m by kind (sea coast, fjord side, lake
shore), their coast length (km, cell steps), the drop p99 / max, and the largest sites (y, x, drop, slope).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_s12_sheet_geom_v1 as SG
from c1_island_areas_v1 import PART, FINAL, RF, PROJECT

LIMIT_M = 1100.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--slugs", nargs="*", default=list(PART))
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    res = {}
    k8 = np.ones((3, 3), bool)
    for slug in a.slugs:
        print(f"== {slug}", flush=True)
        P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
        cls, lake_id = P["cls"], P["lake_id"]
        H, W = cls.shape
        z = np.asarray(np.load(RF / f"drainage_integrity_{FINAL[slug]}_{slug}" / f"{slug}_elev_integrity.npy", mmap_mode="r"), np.float32)
        ocean, fjord = cls == 0, cls == 1
        lake = (cls == 2) | (lake_id > 0)
        land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
        near_ocean = land & ndimage.binary_dilation(ocean, k8)
        near_fjord = land & ndimage.binary_dilation(fjord, k8) & ~near_ocean
        # lake level beside a shore cell: the max lake surface among its neighbours (a sealed body has one level)
        zl = np.where(lake, z, -1e9).astype(np.float32)
        lake_lvl = ndimage.maximum_filter(zl, size=3)
        near_lake = land & (lake_lvl > -1e8) & ~near_ocean & ~near_fjord
        g = SG.sheet_geom(slug, H, W)
        dy, dx = g.mean_step_km()
        step_m = 1000.0 * float(min(dy, dx))
        row = dict(final=f"drainage_integrity_{FINAL[slug]}_{slug}", step_km_min=round(step_m / 1000, 4))
        for kind, m, ref in (("sea_coast", near_ocean, 0.0), ("fjord_side", near_fjord, 0.0), ("lake_shore", near_lake, None)):
            ys, xs = np.nonzero(m)
            drop = z[ys, xs].astype(np.float64) - (lake_lvl[ys, xs] if ref is None else ref)
            over = drop > LIMIT_M
            top = np.argsort(-drop)[:8]
            row[kind] = dict(cells=int(m.sum()), coast_km=round(float(m.sum()) * step_m / 1000, 0),
                             drop_p50_p99_max_m=[round(float(v), 0) for v in np.percentile(drop, (50, 99))] + [round(float(drop.max()), 0)] if len(drop) else None,
                             over_1100m_cells=int(over.sum()), over_1100m_km=round(float(over.sum()) * step_m / 1000, 1),
                             over_1100m_share=round(float(over.mean()), 5) if len(drop) else 0.0,
                             over_slope_deg_p50=(round(float(np.degrees(np.arctan(np.median(drop[over]) / step_m))), 1) if over.any() else None),
                             largest=[dict(y=int(ys[i]), x=int(xs[i]), drop_m=round(float(drop[i]), 0),
                                           slope_deg=round(float(np.degrees(np.arctan(drop[i] / step_m))), 1)) for i in top] if len(drop) else [])
        res[slug] = row
        print("   ", {k: (row[k]["over_1100m_cells"], row[k]["drop_p50_p99_max_m"]) for k in ("sea_coast", "fjord_side", "lake_shore")}, flush=True)
        del z, cls, lake_id, zl, lake_lvl
    doc = dict(producer="c1_sea_cliff_check_v1.py", date=str(date.today()),
               authority="the author 2026-10-01 (ADQ-145): illiriac sea cliffs at most 1,100 m before crumbling; R104-5 (recorded, not fixed)",
               limit_m=LIMIT_M, method="coastal land cell height above the adjacent water (one-cell step); slope = atan(drop / min cell step)",
               sheets=res)
    (out / "sea_cliff_check.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
