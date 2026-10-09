"""Polnaria -> world handoff, v2 — rebuilt from CURRENT data (heals audit F09 / 4.9).

The v1 handoff consumed the superseded `polnaria_elev_native.npy` (pre-R7 elevation) and
the pre-R10-4 projection. This rebuild consumes:
  * elevation: heights_v12_20260919_v4/polnaria_elev_v12.npy (current generation)
  * land:      partition_20260919_v2/polnaria_partition.npz land_final
  * projection: the R10-4 FITTED azimuthal-equidistant (fit2/polnaria_fit.json), via the
    metric library's `azeq_south_px` (fixture-anchored: reproduces the fit's counts).

Overlay rules per R6-3/R5-4: where both drawings show land, Polnaria's detail elevation
wins; world-wins cells (world land, Polnaria water) keep the world's land with the plains
fill (metric-true great-circle nearest-ocean, the audit's spherical method); detail-only
cells are land under R5-4. Off-grid fraction is reported by native land pixels and by
spherical area. Output: a NEW run dir; nothing overwritten.
"""
import json, sys
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M

FIT = (PROJECT / "v3_new_world/modeling/intermediates/rf1/polnaria_20260918_v4/"
       "fit2/polnaria_fit.json")
ELEV = (PROJECT / "v3_new_world/modeling/intermediates/rf1/heights_v12_20260919_v4/"
        "polnaria_elev_v12.npy")
PARTP = (PROJECT / "v3_new_world/modeling/intermediates/rf1/partition_20260919_v2/"
         "polnaria_partition.npz")
WORLD_LAND = (PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/"
              "_world_land_red8.npy")
OUT = (PROJECT / "v3_new_world/modeling/intermediates/rf1/"
       "polnaria_world_20260919_v2")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None,
                    help="new generation directory (required to rerun: existing "
                         "generations are immutable)")
    a = ap.parse_args()
    out = Path(a.out) if a.out else OUT
    # S7-06 immutability guard (R25-1): published generations are frozen. Refuse to
    # overwrite; a rerun must name a NEW generation directory via --out.
    hit = [str(p) for p in (out / "polnaria_on_world_v2.npz",
                            out / "report.json") if p.exists()]
    if hit:
        raise SystemExit("REFUSED (S7-06 guard): outputs already exist and generations "
                         "are immutable — pass --out <new dir>:\n  " + "\n  ".join(hit))
    out.mkdir(parents=True, exist_ok=True)
    fit = json.loads(FIT.read_text(encoding="utf-8"))["fitted"]
    elev = np.load(ELEV, allow_pickle=False)
    pland = np.load(PARTP, allow_pickle=False)["land_final"]
    world = np.load(WORLD_LAND, allow_pickle=False)
    Hr, Wr = world.shape
    lat, lon = M.world_latlon((Hr, Wr))
    LA = np.repeat(lat[:, None], Wr, 1)
    LO = np.repeat(lon[None, :], Hr, 0)

    px, py = M.azeq_south_px(LA, LO, fit["center_xy"], fit["px_per_deg_colat"],
                             fit["lon_rotation_deg"], fit["lon_flipped"])
    ix, iy = np.rint(px).astype(np.int64), np.rint(py).astype(np.int64)
    ok = (ix >= 0) & (ix < pland.shape[1]) & (iy >= 0) & (iy < pland.shape[0]) \
        & (LA <= -50.0)                      # southern cap only
    poln_land = np.zeros((Hr, Wr), bool)
    poln_elev = np.zeros((Hr, Wr), np.float32)
    poln_land[ok] = pland[iy[ok], ix[ok]]
    poln_elev[ok] = elev[iy[ok], ix[ok]]
    zone = ok

    world_wins = zone & world & ~poln_land   # world land where Polnaria shows water
    detail_only = zone & poln_land & ~world  # R5-4: Polnaria land over blank world ocean
    final_land = (world & ~zone) | poln_land | world_wins
    final_elev = np.where(poln_land, poln_elev, 0.0).astype(np.float32)

    # world-wins fill: plains formula on metric-true great-circle nearest-ocean distance
    if world_wins.any():
        oy, ox = np.nonzero(~final_land)
        qy, qx = np.nonzero(world_wins)
        d = M.nearest_gc_km(LA[oy, ox], LO[oy, ox], LA[qy, qx], LO[qy, qx])
        final_elev[qy, qx] = M.plains_height_m(d).astype(np.float32)

    # off-grid accounting: native land beyond the world frame (colat > rim at 84.375S edge)
    ys, xs = np.nonzero(pland)
    cx, cy = fit["center_xy"]
    r_px = np.hypot(xs - cx, ys - cy)
    colat = r_px / fit["px_per_deg_colat"]
    on_grid = colat >= (90.0 - M.WORLD_LAT_MAX)   # colat >= 5.625 deg is on the frame
    off_px_frac = 1.0 - on_grid.mean()
    # spherical-area weighting: native azeq cell area scales ~ colat (ring circumference)
    w = np.maximum(colat, 1e-6)
    off_area_frac = float(w[~on_grid].sum() / w.sum())

    report = {
        "producer": Path(__file__).name, "date": str(date.today()),
        "authority": "R6-3 overlay, R5-4 preservation, R10-4 fitted projection; heals "
                     "audit F09 (superseded-input handoff)",
        "inputs": {"elev": str(ELEV), "land": str(PARTP), "fit": str(FIT),
                   "world_land": str(WORLD_LAND)},
        "counts": {"zone_cells": int(zone.sum()), "poln_land": int(poln_land.sum()),
                   "world_wins": int(world_wins.sum()),
                   "detail_only": int(detail_only.sum())},
        "off_grid_native_land_px_frac": round(float(off_px_frac), 4),
        "off_grid_area_weighted_frac": round(off_area_frac, 4),
        "reference": "audit re-measure: 29.26% under the fitted rim (area basis)",
    }
    np.savez_compressed(out / "polnaria_on_world_v2.npz", poln_land=poln_land,
                        poln_elev=poln_elev, zone=zone, world_wins=world_wins,
                        detail_only=detail_only, final_land=final_land,
                        final_elev=final_elev, _meta=np.array(json.dumps(report)))
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], indent=1))
    print("off-grid: native-px", report["off_grid_native_land_px_frac"],
          "| area-weighted", report["off_grid_area_weighted_frac"])
    print("HANDOFF_OK", out)


if __name__ == "__main__":
    main()
