"""c1_sea_cliff_check_v2.py -- v1 + the chain's gate (2026-10-01, R108-1): --slug / --heights / --partition measure one sheet's
given surface on a given partition (the rollout chain after the sea-cliff collapse and the integrity pass); per kind the cells
above the limit + --gate-tol-m (0.5 m); a per-sheet "gate" record and a "sea-cliff gates:" line. Without them, v1's run. --
v1's text follows.
c1_sea_cliff_check_v1.py -- the rolled surfaces measured against the author's illiriac sea-cliff limit (2026-10-01, ADQ-145:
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
    ap.add_argument("--slug", default=None, help="v2: one sheet (with --heights / --partition: the chain's gate)")
    ap.add_argument("--heights", default=None, help="v2: the surface to measure (default: the F67 candidate final surface)")
    ap.add_argument("--partition", default=None, help="v2: the rf1 partition folder (a name under rf1, or a path; default: c1_island_areas_v1.PART)")
    ap.add_argument("--gate-tol-m", type=float, default=0.5, help="v2: the gate holds when no cell of a gated kind stands above the limit + this")
    ap.add_argument("--gate-kinds", nargs="*", default=["sea_coast", "fjord_side", "lake_shore"], help="v2: the kinds the gate covers")
    a = ap.parse_args()
    if a.slug:
        a.slugs = [a.slug]
    if (a.heights or a.partition) and len(a.slugs) != 1:
        raise SystemExit("REFUSED: --heights / --partition need exactly one sheet (--slug)")
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    res = {}
    k8 = np.ones((3, 3), bool)
    for slug in a.slugs:
        print(f"== {slug}", flush=True)
        pdir = (Path(a.partition) if Path(a.partition).exists() else RF / a.partition) if a.partition else RF / PART[slug]
        P = np.load(pdir / f"{slug}_partition.npz")
        cls, lake_id = P["cls"], P["lake_id"]
        H, W = cls.shape
        z_path = Path(a.heights) if a.heights else RF / f"drainage_integrity_{FINAL[slug]}_{slug}" / f"{slug}_elev_integrity.npy"
        z = np.asarray(np.load(z_path, mmap_mode="r"), np.float32)
        if z.shape != (H, W):
            raise SystemExit(f"REFUSED: heights {z.shape} != partition {(H, W)}")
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
        row = dict(final=z_path.parent.name, heights=str(z_path), partition=pdir.name, step_km_min=round(step_m / 1000, 4))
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
            row[kind]["over_limit_plus_tol_cells"] = int((drop > LIMIT_M + a.gate_tol_m).sum())
        row["gate"] = dict(limit_m=LIMIT_M, tol_m=a.gate_tol_m, kinds=list(a.gate_kinds),
                           over_cells={k: row[k]["over_limit_plus_tol_cells"] for k in a.gate_kinds},
                           ok=bool(all(row[k]["over_limit_plus_tol_cells"] == 0 for k in a.gate_kinds)))
        res[slug] = row
        print("   ", {k: (row[k]["over_1100m_cells"], row[k]["drop_p50_p99_max_m"]) for k in ("sea_coast", "fjord_side", "lake_shore")}, flush=True)
        print(f"    sea-cliff gates: {'GREEN' if row['gate']['ok'] else 'RED'} {row['gate']['over_cells']} (limit {LIMIT_M:g} + {a.gate_tol_m:g} m)", flush=True)
        del z, cls, lake_id, zl, lake_lvl
    doc = dict(producer="c1_sea_cliff_check_v2.py", date=str(date.today()),
               authority="the author 2026-10-01 (ADQ-145): illiriac sea cliffs at most 1,100 m before crumbling; R104-5 (recorded, not fixed)",
               limit_m=LIMIT_M, method="coastal land cell height above the adjacent water (one-cell step); slope = atan(drop / min cell step)",
               gate_all_ok=bool(all(r["gate"]["ok"] for r in res.values())), sheets=res)
    (out / "sea_cliff_check.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
