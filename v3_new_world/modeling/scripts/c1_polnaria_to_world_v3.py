"""Polnaria -> world handoff, v3 — corrects the v2 area Jacobian (audit S7-07, R25-1).

v2's off-grid area weighting used w = colat, double-counting the radial growth already
present in the planar pixel grid (pixel count in an annulus already scales with c). For
an azimuthal-equidistant projection of a sphere the correct per-PIXEL area conversion is

    dA_sphere / dA_plane = (R^2 sin(c) dc dtheta) / (R^2 c dc dtheta) = sin(c)/c,

with limit 1 at the pole (c = colatitude in RADIANS). v2 reported 14.40% off-grid area;
the correct quadrature gives ~29.49% (audit `polar.json`). Everything else is v2's
method (R6-3 overlay, R5-4 preservation, R10-4 fitted projection); this is a derived
numerical correction, not a new canon-area ruling.

v3 additions (S7-06 direction): sha256 input hashes in the report; physical off-grid
area in km^2; analytic areas of BOTH world-frame-omitted polar caps (|lat| > 84.375) so
downstream climate can carry real cap budgets, not just a scalar fraction.

Self-test: ``--selftest`` checks the sin(c)/c quadrature against the analytic spherical
cap area 2*pi*R^2*(1-cos c) on synthetic discs (no project data touched).
"""
import hashlib
import json
import sys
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
       "polnaria_world_20260919_v3")


def area_weight(colat_deg):
    """Per-pixel spherical/planar area ratio for azeq: sin(c)/c, limit 1 at the pole."""
    c = np.radians(np.asarray(colat_deg, np.float64))
    return np.where(c > 1e-12, np.sin(np.maximum(c, 1e-12)) / np.maximum(c, 1e-12), 1.0)


def cap_area_km2(colat_deg):
    """Analytic spherical cap area 2*pi*R^2*(1-cos c)."""
    return 2.0 * np.pi * M.RADIUS_KM ** 2 * (1.0 - np.cos(np.radians(colat_deg)))


def selftest():
    """sin(c)/c quadrature vs analytic cap areas on synthetic pixel discs."""
    fails = []
    for cap_deg, ppd in ((10.0, 40.0), (30.0, 20.0), (5.625, 60.0)):
        r_max = cap_deg * ppd
        n = int(np.ceil(r_max)) * 2 + 3
        cy = cx = n // 2
        yy, xx = np.mgrid[0:n, 0:n]
        r = np.hypot(xx - cx, yy - cy)
        inside = r <= r_max
        colat = r[inside] / ppd
        # planar pixel area in km^2: (km per degree colat / ppd)^2 per pixel
        px_km2 = (M.KM_PER_DEG / ppd) ** 2
        est = float((area_weight(colat) * px_km2).sum())
        ref = float(cap_area_km2(cap_deg))
        rel = abs(est - ref) / ref
        ok = rel < 2e-3
        print(f"{'PASS' if ok else 'FAIL'} cap {cap_deg:>6.3f}deg  est {est:.6g} "
              f"ref {ref:.6g}  rel {rel:.2e}")
        if not ok:
            fails.append(cap_deg)
    # limit behaviour and monotonicity of the weight itself
    w = area_weight(np.array([0.0, 1e-9, 30.0, 60.0, 89.0]))
    ok = abs(w[0] - 1.0) < 1e-12 and np.all(np.diff(w) <= 0) \
        and np.all(np.diff(w[1:]) < 0) and w[-1] > 0.6
    print(("PASS" if ok else "FAIL") + " weight limit/monotone", np.round(w, 6).tolist())
    if not ok:
        fails.append("weight")
    print("SELFTEST " + ("GREEN" if not fails else f"FAILURES {fails}"))
    return 0 if not fails else 1


def sha256(path, chunk=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None,
                    help="new generation directory (required to rerun: existing "
                         "generations are immutable)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        raise SystemExit(selftest())
    out = Path(a.out) if a.out else OUT
    # S7-06 immutability guard (R25-1): published generations are frozen. Refuse to
    # overwrite; a rerun must name a NEW generation directory via --out.
    hit = [str(p) for p in (out / "polnaria_on_world_v3.npz",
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

    # off-grid accounting: native land beyond the world frame (colat < 5.625 deg)
    ys, xs = np.nonzero(pland)
    cx, cy = fit["center_xy"]
    r_px = np.hypot(xs - cx, ys - cy)
    colat = r_px / fit["px_per_deg_colat"]
    on_grid = colat >= (90.0 - M.WORLD_LAT_MAX)   # colat >= 5.625 deg is on the frame
    off_px_frac = 1.0 - float(on_grid.mean())
    # S7-07 fix: per-pixel spherical area weight is sin(c)/c (v2 wrongly used w = c,
    # double-counting the planar radial growth; it reported 14.40%)
    w = area_weight(colat)
    off_area_frac = float(w[~on_grid].sum() / w.sum())
    native_px_km2 = (M.KM_PER_DEG / fit["px_per_deg_colat"]) ** 2
    off_area_km2 = float((w[~on_grid] * native_px_km2).sum())
    land_area_km2 = float((w * native_px_km2).sum())

    report = {
        "producer": Path(__file__).name, "date": str(date.today()),
        "authority": "R6-3 overlay, R5-4 preservation, R10-4 fitted projection; v3 "
                     "corrects the v2 off-grid area Jacobian to sin(c)/c (audit S7-07, "
                     "adopted R25-1; derived numerical correction, not new canon)",
        "inputs": {"elev": str(ELEV), "land": str(PARTP), "fit": str(FIT),
                   "world_land": str(WORLD_LAND)},
        "input_sha256": {"elev": sha256(ELEV), "land": sha256(PARTP),
                         "fit": sha256(FIT), "world_land": sha256(WORLD_LAND)},
        "counts": {"zone_cells": int(zone.sum()), "poln_land": int(poln_land.sum()),
                   "world_wins": int(world_wins.sum()),
                   "detail_only": int(detail_only.sum())},
        "off_grid_native_land_px_frac": round(off_px_frac, 6),
        "off_grid_area_weighted_frac": round(off_area_frac, 6),
        "off_grid_land_area_km2": round(off_area_km2, 0),
        "polnaria_land_area_km2": round(land_area_km2, 0),
        "omitted_cap_area_km2": {
            "south_cap_below_-84.375": round(float(cap_area_km2(5.625)), 0),
            "north_cap_above_+84.375": round(float(cap_area_km2(5.625)), 0),
            "note": "full spherical cap areas (land+ocean) beyond the world frame; "
                    "downstream climate carries these as real budget regions"},
        "reference": "prior figures: v2 area 14.4048% (defective Jacobian); audit "
                     "pixel-basis 29.26-29.41%; audit corrected quadrature 29.4906%",
    }
    np.savez_compressed(out / "polnaria_on_world_v3.npz", poln_land=poln_land,
                        poln_elev=poln_elev, zone=zone, world_wins=world_wins,
                        detail_only=detail_only, final_land=final_land,
                        final_elev=final_elev, _meta=np.array(json.dumps(report)))
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], indent=1))
    print("off-grid: native-px", report["off_grid_native_land_px_frac"],
          "| area-weighted", report["off_grid_area_weighted_frac"],
          "| km2", report["off_grid_land_area_km2"])
    print("HANDOFF_OK", out)


if __name__ == "__main__":
    main()
