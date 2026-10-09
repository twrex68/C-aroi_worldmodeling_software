#!/usr/bin/env python3
"""
c1_bathymetry_ridge_exp_v1.py  --  D08 EXPERIMENT bed: bed v7 + the coarse
Jenti-Sironia spreading ridge. NOT a production bed.

AUTHORITY
---------
R47-3 sited the candidate (option b): "NE-SW through the northern basin,
~340E -> 20E, +10 to +50 N", to be solved rather than assumed, and moved if it
deflects warmth away from Sironia/Maris. R66-6: the author directs the physics
be finished first, and this is the D08 experiment. S10 plan step 8: "no-ridge
versus the coarse Jenti-Sironia candidate, same forcing, same calibration,
same stopping rule."

GEOMETRY (declared; a COARSE candidate, as the plan specifies)
--------------------------------------------------------------
Axis: the great-circle arc (10 N, 340 E) -> (50 N, 20 E). No transforms.
Depth off-axis, the age-depth law of a spreading ridge:
    d(x) = 2,500 m + 350 m * sqrt(age),  age = x / (20 km/Myr)
i.e. Parsons-Sclater with a 2 cm/yr half-rate: 2,500 m at the crest, 4,250 m
at 500 km, 4,975 m at 1,000 km. The bed is only ever RAISED to d(x) (a ridge
cannot deepen a shelf or a basin that is already shallow); the ends taper
over 400 km so the ridge dies into the plain rather than stopping.

MEAN-DEPTH COMPENSATION (declared)
----------------------------------
R43-2 holds the ocean mean at 3,834 m (bed v7 gate 1, band 3,760-3,870). A
ridge is real relief that the mean must absorb, and on a real seafloor the
ridge IS what shapes the abyss (bed v5's flat-floor flag: one 1,000 m band held
51% of the ocean for lack of it). The volume the ridge adds is taken back from
the ABYSSAL PLAIN away from the ridge: cells deeper than 3,500 m and more than
1,500 km from the axis are deepened by one uniform factor chosen to restore
the area-weighted mean exactly. Trenches are excluded (deeper than 7,000 m)
so the three canon deeps stay exact.

Run:  python c1_bathymetry_ridge_exp_v1.py
"""

import hashlib
import json
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as M

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SRC = RF / "bathymetry_20260922_v7/bathymetry_v7.npz"
GEN = RF / "bathymetry_20260922_v8_exp_ridge"

P1, P2 = (10.0, 340.0), (50.0, 20.0)          # (lat, lon)
CREST_M, SUBS_M, HALF_RATE_KM_MYR = 2500.0, 350.0, 20.0
END_TAPER_KM = 400.0
COMP_MIN_DEPTH_M, COMP_MIN_DIST_KM, TRENCH_M = 3500.0, 1500.0, 7000.0
MEAN_TARGET = 3834.0


def unit(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def main():
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    b = np.load(SRC, allow_pickle=False)
    z, land = b["z_bed"].astype(np.float64), b["land"]
    H, W = land.shape
    lat, lon = M.world_latlon((H, W))
    LA = np.repeat(lat[:, None], W, 1)
    LO = np.repeat((lon % 360)[None, :], H, 0)
    area = np.repeat(np.atleast_1d(M.cell_area_km2(lat, 2 * M.WORLD_LAT_MAX / H, 360.0 / W))[:, None], W, 1)
    R = M.RADIUS_KM
    ocean = ~land

    # distance to the great-circle SEGMENT P1-P2
    a, c = unit(*P1), unit(*P2)
    n = np.cross(a, c); n /= np.linalg.norm(n)
    X = unit(LA, LO)
    xt = np.arcsin(np.clip(X @ n, -1, 1))                 # signed cross-track angle
    proj = X - np.outer((X @ n).ravel(), n).reshape(X.shape)
    proj /= np.linalg.norm(proj, axis=-1, keepdims=True)
    ang_a = np.arctan2(np.linalg.norm(np.cross(a, proj), axis=-1), proj @ a)
    ang_c = np.arctan2(np.linalg.norm(np.cross(c, proj), axis=-1), proj @ c)
    L = np.arctan2(np.linalg.norm(np.cross(a, c)), a @ c)
    on_seg = (ang_a <= L + 1e-9) & (ang_c <= L + 1e-9)
    d_ax = np.abs(xt) * R
    d_end = np.minimum(np.arccos(np.clip(X @ a, -1, 1)), np.arccos(np.clip(X @ c, -1, 1))) * R
    beyond = np.where(on_seg, 0.0, d_end)                 # km past the nearer end
    d_eff = np.where(on_seg, d_ax, d_end)
    age = d_eff / HALF_RATE_KM_MYR
    d_ridge = CREST_M + SUBS_M * np.sqrt(age)
    taper = np.exp(-0.5 * (beyond / END_TAPER_KM) ** 2)
    depth0 = -z
    target = depth0 - taper * np.maximum(depth0 - d_ridge, 0.0)   # raise only
    depth1 = np.where(ocean, np.minimum(depth0, target), depth0)
    raised = ocean & (depth1 < depth0 - 1.0)
    print("=" * 74)
    print("D08 EXPERIMENT BED -- bed v7 + the coarse Jenti-Sironia ridge")
    print("=" * 74)
    print(f"  axis {P1} -> {P2}, arc length {L*R:,.0f} km")
    print(f"  cells raised {int(raised.sum()):,}; area {area[raised].sum()*0.386102/1e6:.2f} M sq mi; "
          f"max uplift {float((depth0-depth1)[raised].max()):,.0f} m, "
          f"mean {float(np.average((depth0-depth1)[raised], weights=area[raised])):,.0f} m")
    mean0 = float(np.average(depth0[ocean], weights=area[ocean]))
    mean1 = float(np.average(depth1[ocean], weights=area[ocean]))

    far = ocean & (depth1 > COMP_MIN_DEPTH_M) & (depth1 < TRENCH_M) & (d_eff > COMP_MIN_DIST_KM)
    deficit = (MEAN_TARGET - mean1) * area[ocean].sum()          # km2*m to add
    base = float((depth1[far] * area[far]).sum())
    k = 1.0 + deficit / base
    depth2 = np.where(far, depth1 * k, depth1)
    mean2 = float(np.average(depth2[ocean], weights=area[ocean]))
    print(f"  ocean mean: v7 {mean0:,.1f} m -> ridge {mean1:,.1f} m -> compensated {mean2:,.1f} m "
          f"(target {MEAN_TARGET:,.0f}); far-abyss factor x{k:.4f} over "
          f"{area[far].sum()*0.386102/1e6:.1f} M sq mi")
    print(f"  deepest: v7 {depth0[ocean].max():,.0f} m -> {depth2[ocean].max():,.0f} m (trenches untouched)")
    band_frac = float(area[ocean & (np.abs(depth2 - 4500) < 500)].sum() / area[ocean].sum())
    band_frac0 = float(area[ocean & (np.abs(depth0 - 4500) < 500)].sum() / area[ocean].sum())
    print(f"  4,000-5,000 m band share: {100*band_frac0:.1f}% -> {100*band_frac:.1f}%")
    assert not (land != b["land"]).any()
    assert abs(mean2 - MEAN_TARGET) < 0.5

    GEN.mkdir(parents=True)
    out = {k_: b[k_] for k_ in b.files}
    out["z_bed"] = (-depth2).astype(np.float32)
    out["ridge_dist_km"] = d_eff.astype(np.float32)
    np.savez_compressed(GEN / "bathymetry_v8_exp_ridge.npz", **out)
    (GEN / "report.json").write_text(json.dumps(dict(
        producer="c1_bathymetry_ridge_exp_v1.py", date=str(date.today()),
        status="EXPERIMENT (R66-6, D08) - not a production bed",
        source=dict(path=str(SRC.relative_to(PROJECT)).replace("\\", "/"),
                    sha256=hashlib.sha256(SRC.read_bytes()).hexdigest()),
        axis=dict(p1=P1, p2=P2, arc_km=L * R),
        law=dict(crest_m=CREST_M, subsidence_m_per_sqrtMyr=SUBS_M,
                 half_rate_km_per_Myr=HALF_RATE_KM_MYR, end_taper_km=END_TAPER_KM),
        raised_cells=int(raised.sum()),
        raised_area_Msqmi=float(area[raised].sum() * 0.386102 / 1e6),
        ocean_mean_m=[mean0, mean1, mean2], compensation_factor=k,
        band_4000_5000_share=[band_frac0, band_frac]), indent=1), encoding="utf-8")
    print(f"\nwrote {GEN.name}/")


if __name__ == "__main__":
    main()
