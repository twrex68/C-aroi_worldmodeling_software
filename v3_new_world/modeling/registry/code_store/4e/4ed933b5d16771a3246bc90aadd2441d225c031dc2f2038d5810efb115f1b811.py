"""Fixture suite for cearoi_metric_v1 (S6 Phase A.3).

The regression anchors are the S5 audit's own measured numbers (F08 evidence), so the fix is
proven against the same evidence that exposed the defect. Run:
    python test_cearoi_metric_v1.py
Exit 0 with FIXTURES_OK on success; any failure raises.
"""
import json
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as M

PROJECT = Path(__file__).resolve().parents[3]
AUDIT = PROJECT / "ChatGPT/physical_model/outputs/s5_audit_20260919_01"
POLN = (PROJECT / "v3_new_world/modeling/intermediates/rf1/polnaria_20260918_v4/"
        "world_filled/polnaria_on_world.npz")


def t01_constants():
    # R = 10,512.07 km (R53-3, debt D3). The previous 10,509.0 came from the
    # constants doc rounding 6,531.9 mi DOWN to 6,530; every length was 0.029% short.
    assert abs(M.RADIUS_KM - 10512.07) < 1e-9
    assert abs(M.RADIUS_KM_SUPERSEDED - 10509.0) < 1e-9
    assert abs(M.CIRC_KM - 66049.29) < 0.05, M.CIRC_KM
    assert abs(M.KM_PER_DEG - 183.4703) < 0.005, M.KM_PER_DEG
    # internal consistency: 1° of arc == KM_PER_DEG exactly
    assert abs(M.RADIUS_KM * np.pi / 180.0 - M.KM_PER_DEG) < 1e-9


def t02_ew_scale_at_80():
    # Audit F08: at 80° one degree east-west is ~17% of one north-south.
    frac = M.ew_km_per_deg(80.0) / M.KM_PER_DEG
    assert abs(frac - np.cos(np.radians(80.0))) < 1e-12
    assert 0.17 < frac < 0.18, frac


def t03_haversine_basics():
    assert abs(M.gc_km(0, 0, 0, 1) - M.KM_PER_DEG) < 1e-6          # 1° along equator
    assert abs(M.gc_km(-90, 0, 90, 0) - M.CIRC_KM / 2) < 1e-6      # pole to pole
    assert abs(M.gc_km(0, 179.5, 0, -179.5) - M.KM_PER_DEG) < 1e-6  # antimeridian wrap
    assert abs(M.gc_km(45, 10, 45, 10)) < 1e-9                     # coincident


def t04_nearest_matches_haversine():
    rng = np.random.default_rng(20260919)
    src = rng.uniform([-84, 0], [84, 360], (200, 2))
    q = rng.uniform([-84, 0], [84, 360], (500, 2))
    d_tree = M.nearest_gc_km(src[:, 0], src[:, 1], q[:, 0], q[:, 1])
    d_full = M.gc_km(q[:, 0][:, None], q[:, 1][:, None],
                     src[:, 0][None, :], src[:, 1][None, :]).min(1)
    assert np.max(np.abs(d_tree - d_full)) < 1e-6, np.max(np.abs(d_tree - d_full))


def t05_area_budget():
    # Sum of all world-frame cell areas ~= sphere area within +-84.375° (spherical zone).
    H, W = 481, 1024
    lat, _ = M.world_latlon((H, W))
    cell = M.cell_area_km2(lat, 2 * M.WORLD_LAT_MAX / H, 360.0 / W)[:, None]
    total = float(cell.sum() * W)
    # NOTE: equirect cos-weighted sum approximates the exact zone area 4*pi*R^2*sin(latmax)
    exact = 4 * np.pi * M.RADIUS_KM ** 2 * np.sin(np.radians(M.WORLD_LAT_MAX))
    assert abs(total - exact) / exact < 2e-4, (total, exact)


def t06_wrap_dlon():
    assert M.wrap_dlon(350.0) == -10.0
    assert M.wrap_dlon(-190.0) == 170.0
    assert M.wrap_dlon(180.0) == -180.0


def t07_audit_polar_fill_reproduction():
    """Reproduce the audit's spherical polar-fill mean (polar_fill_metric.json):
    great-circle nearest ocean cell center for the 2,625 world-wins cells, plains formula.
    This is the F08 regression anchor.

    RADIUS NOTE (R53-3, 2026-09-22). The stored anchor 151.5433 m was measured at the
    superseded R = 10,509.0 km and is reproduced EXACTLY at that radius. At the corrected
    R = 10,512.07 km the same computation gives 151.5563 m, a delta of +0.013 m -- well
    inside the 0.05 m tolerance, so the anchor still holds and is deliberately NOT
    restated. The 0.029% radius correction is visible here and harmless."""
    ref = json.loads((AUDIT / "polar_fill_metric.json").read_text(encoding="utf-8"))
    z = np.load(POLN, allow_pickle=False)
    land, wins = z["final_land"], z["world_wins"]
    assert int(wins.sum()) == ref["cells"] == 2625
    lat, lon = M.world_latlon(land.shape)
    LAT = np.repeat(lat[:, None], land.shape[1], 1)
    LON = np.repeat(lon[None, :], land.shape[0], 0)
    oy, ox = np.nonzero(~land)
    qy, qx = np.nonzero(wins)
    d = M.nearest_gc_km(LAT[oy, ox], LON[oy, ox], LAT[qy, qx], LON[qy, qx])
    mean_m = float(M.plains_height_m(d).mean())
    assert abs(mean_m - ref["spherical_mean_m"]) < 0.05, (mean_m, ref["spherical_mean_m"])
    # and the audit's measured raster-metric error remains representative
    assert abs(ref["actual_mean_m"] - 157.528) < 0.01


def t09_polnaria_polar_adapter():
    """Reproduce the R10-4 projection fit's overlay counts exactly (F09/polar anchor):
    both_land 11,105 · world_only 2,231 · polnaria_only 1,440 within colat <= 26°."""
    fit = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                      "polnaria_20260918_v4/fit2/polnaria_fit.json").read_text("utf-8"))["fitted"]
    world = np.load(PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/"
                    "_world_land_red8.npy", allow_pickle=False)
    pol = np.load(PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                  "polnaria_20260918_v5/polnaria_rf1_masks.npz",
                  allow_pickle=False)["land"]
    H, W = world.shape
    lat, lon = M.world_latlon((H, W))
    rows = np.flatnonzero(lat <= -(90.0 - 26.0))
    LA, LO = np.meshgrid(lat[rows], lon, indexing="ij")
    px, py = M.azeq_south_px(LA, LO, fit["center_xy"], fit["px_per_deg_colat"],
                             fit["lon_rotation_deg"], fit["lon_flipped"])
    ix, iy = np.rint(px).astype(np.int64), np.rint(py).astype(np.int64)
    ok = (ix >= 0) & (ix < pol.shape[1]) & (iy >= 0) & (iy < pol.shape[0])
    pl = np.zeros_like(ok)
    pl[ok] = pol[iy[ok], ix[ok]]
    wl = world[rows][:, :]
    both = int((pl & wl).sum()); wo = int((wl & ~pl).sum()); po = int((pl & ~wl).sum())
    assert (both, wo, po) == (11105, 2231, 1440), (both, wo, po)


def t08_edt_km_anisotropy():
    m = np.ones((11, 11), bool); m[5, 5] = False
    d = M.edt_km(m, ns_km_px=2.0, ew_km_px=0.5)
    assert abs(d[5, 7] - 1.0) < 1e-9      # 2 px east at 0.5 km/px
    assert abs(d[7, 5] - 4.0) < 1e-9      # 2 px south at 2.0 km/px


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("t") and callable(v)}.items()):
        fn()
        print(f"{name} ok")
    print("FIXTURES_OK")
