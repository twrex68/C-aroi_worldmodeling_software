"""Fixtures for erosion engine v4 (DT-03/04/05 repairs, R32-1). The three
adopted-audit counterexamples become permanent fixtures, plus a v3 regression
on orthogonal geometry. Run compiled on this host (actual JIT results — the
audit's probes were source-level without numba; these are the JIT parity run
it asked for).

t16  DT-03: Sironia's REAL rotated transform at native block (10,65),
     78.33N. (a) the true short-family diagonal ~0.218 km vs the v3
     assumption hypot(dy,dx) ~0.732 km (audit: +236%), both checked against
     an independent great-circle length; (b) a 3x3 routing probe where the
     v3 metric picks the wrong neighbour and the v4 per-cell metric picks
     the physically steepest one.
t17  DT-04: the diffusion bed-inversion toy (protected 30 m donor, 29.9999 m
     receiver, high lateral banks, default D): v4's end-of-step gate raises
     BedConnectivityError on the declared required connection and counts a
     new interior pit; the D=0 control passes clean.
t18  DT-05: (a) K as a field — zero-K province stays bit-identical while the
     nonzero province incises (shared solve, no closed catchments); scalar
     control stays monotone (the audit's passing control); (b) D as a field —
     harmonic face coefficient: zero-D region static, global volume conserved
     to fp on a closed domain.
t19  regression: orthogonal scalar geometry reproduces v3 step-for-step
     (rtol 1e-6) — geom_from_rows is v3's geometry exactly.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_erosion_v3 as E3
import cearoi_erosion_v4 as E4
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M

REFIT = Path(__file__).resolve().parents[3] / \
    "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
BLOCK = 96


def _great_circle_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * np.arcsin(np.sqrt(a)) * M.KM_PER_DEG * 180.0 / np.pi


def _sironia_frame():
    nt = G.NativeTransform.from_json(REFIT / "sironia/candidate_transform.json")
    y0, x0 = 10 * BLOCK + 48, 65 * BLOCK + 48       # audit block (10,65)
    J = nt.jacobian()
    WH, WW = nt.world_shape
    ns_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG
    ew_eq = (360.0 / WW) * M.KM_PER_DEG
    return nt, J, ns_km, ew_eq, y0, x0


def t16_sironia_diagonal_metric():
    nt, J, ns_km, ew_eq, y0, x0 = _sironia_frame()
    lat0 = nt.latlon(y0, x0)[0]
    assert abs(lat0) > 70.0, f"expected the audit's high-latitude block, {lat0}"
    # per-cell frame on a 3x3 window
    yy, xx = np.mgrid[y0 - 1:y0 + 2, x0 - 1:x0 + 2].astype(np.float64)
    lat = nt.latlon(yy, xx)[0]
    geom = E4.geom_from_affine(J, ns_km, ew_eq, lat)
    gyy, gxy = float(geom["gyy"][1, 1]), float(geom["gxy"][1, 1])
    gyx, gxx = float(geom["gyx"][1, 1]), float(geom["gxx"][1, 1])

    def L(dy, dx):
        return np.hypot(dy * gyy + dx * gyx, dy * gxy + dx * gxx)
    d_a, d_b = L(1, 1), L(1, -1)                    # the two diagonal FAMILIES
    short, long_ = min(d_a, d_b), max(d_a, d_b)
    # independent great-circle check of BOTH diagonals
    for (dy, dx), val in (((1, 1), d_a), ((1, -1), d_b)):
        la1, lo1 = nt.latlon(y0, x0)
        la2, lo2 = nt.latlon(y0 + dy, x0 + dx)
        gc = _great_circle_km(la1, lo1, la2, lo2)
        assert abs(val - gc) / gc < 0.01, (val, gc)
    # the audit's numbers: true short diagonal ~0.21772 km; the v3
    # assumption hypot(dy_km, dx_km) at this latitude ~0.73233 km (+236%)
    dy_km, dx_km = nt.step_km(lat0)
    v3_diag = float(np.hypot(dy_km, dx_km))
    assert abs(short - 0.21772) < 0.005, short
    assert abs(v3_diag - 0.73233) < 0.01, v3_diag
    assert v3_diag / short > 3.0
    assert long_ / short > 2.0, "diagonal families must differ on a skew grid"

    # (b) routing probe: drop chosen so the equal-diagonal metric picks the
    # long-family neighbour while the true metric picks the short-family one
    short_is_a = d_a <= d_b
    tgt_dy, tgt_dx = (1, 1) if short_is_a else (1, -1)
    alt_dy, alt_dx = (1, -1) if short_is_a else (1, 1)
    drop_alt = 1.0
    s_alt = drop_alt / (L(alt_dy, alt_dx) * 1000.0)
    drop_short = s_alt * np.sqrt((short * 1000.0) * (v3_diag * 1000.0))
    z = np.full((3, 3), 100.0)
    z[1 + tgt_dy, 1 + tgt_dx] = 100.0 - drop_short
    z[1 + alt_dy, 1 + alt_dx] = 100.0 - drop_alt
    seeds = np.zeros((3, 3), bool)
    recv, dist = E4.steepest_receivers(
        z.ravel().astype(np.float64), seeds.ravel(),
        geom["gyy"].ravel(), geom["gxy"].ravel(),
        geom["gyx"].ravel(), geom["gxx"].ravel(), 3, 3, False)
    got = recv[4]
    want = (1 + tgt_dy) * 3 + (1 + tgt_dx)
    assert got == want, f"v4 must route to the true-steepest {want}, got {got}"
    assert abs(dist[4] - short * 1000.0) / (short * 1000.0) < 1e-3
    # the v3 metric (equal diagonals) prefers the other neighbour
    geom_v3 = E4.geom_from_rows(dy_km, dx_km, None, 3, 3)
    recv3, _ = E4.steepest_receivers(
        z.ravel().astype(np.float64), seeds.ravel(),
        geom_v3["gyy"].ravel(), geom_v3["gxy"].ravel(),
        geom_v3["gyx"].ravel(), geom_v3["gxx"].ravel(), 3, 3, False)
    alt_idx = (1 + alt_dy) * 3 + (1 + alt_dx)
    assert recv3[4] == alt_idx, "the equal-diagonal metric picks the wrong cell"
    return (f"Sironia (10,65): true diag {short:.5f} km vs v3 {v3_diag:.5f} "
            f"(+{(v3_diag / short - 1) * 100:.0f}%), both GC-checked; v4 "
            "routes short-family, v3-metric routes wrong")


def _toy_channel():
    z = np.array([[200.0, 200.0, 200.0],
                  [30.0, 29.9999, 0.0],
                  [200.0, 200.0, 200.0]])
    protect = np.zeros((3, 3), np.uint8)
    protect[1, 0] = 1
    outlets = np.zeros((3, 3), bool)
    outlets[1, 2] = True
    geom = E4.geom_from_rows(0.1, 0.1, None, 3, 3)
    req = [(1 * 3 + 0, 1 * 3 + 2)]                  # 30 m cell -> outlet
    return z, protect, outlets, geom, req


def t17_dt04_gate_catches_diffusion_inversion():
    z, protect, outlets, geom, req = _toy_channel()
    params = dict(K=0.0, n_steps=1)                 # pure default-D diffusion
    try:
        E4.erode(z, geom=geom, protect=protect, outlets=outlets,
                 params=params, required_connections=req)
    except E4.BedConnectivityError:
        pass
    else:
        raise AssertionError("gate must catch the diffusion bed inversion")
    zo, rep = E4.erode(z, geom=geom, protect=protect, outlets=outlets,
                       params=params, required_connections=req,
                       on_broken="report")
    bc = rep["bed_connectivity"]
    assert bc["broken"] == 1 and not bc["required_connections"][0]["ok"]
    assert zo[1, 1] > 30.0, f"receiver must have risen above the donor, {zo[1,1]}"
    assert bc["new_interior_pits_final"] >= 1, "the stranded donor is a new pit"
    assert zo[1, 0] == 30.0, "protected donor bit-exact"
    # control: D=0 -> connection intact, nothing raised
    zc, repc = E4.erode(z, geom=geom, protect=protect, outlets=outlets,
                        params=dict(K=0.0, D=0.0, n_steps=1),
                        required_connections=req)
    assert repc["bed_connectivity"]["broken"] == 0
    assert repc["bed_connectivity"]["required_connections"][0]["ok"]
    return (f"diffusion inversion caught (receiver {zo[1, 1]:.4f} m > donor "
            "30 m; raise + report + new-pit count); D=0 control clean")


def t18_dt05_spatial_coefficients():
    H, W = 3, 40
    rng = np.random.default_rng(11)
    z = np.zeros((H, W))
    z[1] = np.linspace(400.0, 0.0, W) + rng.uniform(0, 0.5, W)
    z[0] = z[2] = 500.0
    protect = np.zeros((H, W), np.uint8)
    protect[0] = protect[2] = 1
    outlets = np.zeros((H, W), bool)
    outlets[1, -1] = True
    geom = E4.geom_from_rows(0.5, 0.5, None, H, W)
    kf = np.zeros((H, W))
    kf[:, W // 2:] = 2.0e-5                          # right province erodible
    params = dict(K=kf, Kc=1.0e9, D=0.0, n_steps=3)  # no deposition, no diff
    zo, rep = E4.erode(z, geom=geom, protect=protect, outlets=outlets,
                       params=params)
    assert rep["spatial"]["K"] is True
    left = slice(0, W // 2)
    assert np.array_equal(zo[1, left], z[1, left].astype(np.float32)), \
        "zero-K province must be bit-identical (shared solve, local K)"
    assert (zo[1, W // 2:-1] < z[1, W // 2:-1]).any(), "K province must incise"
    # scalar control: monotone channel stays monotone (audit's control)
    zs, _ = E4.erode(z, geom=geom, protect=protect, outlets=outlets,
                     params=dict(K=2.0e-5, Kc=1.0e9, D=0.0, n_steps=3))
    ch = zs[1]
    assert (np.diff(ch) <= 1e-6).all(), "scalar control must stay monotone"
    # (b) spatial D, closed domain: volume conserved, zero-D region static
    z2 = rng.uniform(0, 100, (6, 8))
    df = np.zeros((6, 8))
    df[:, 4:] = 5.0e-3
    geom2 = E4.geom_from_rows(0.25, 0.25, None, 6, 8)
    out2 = np.zeros((6, 8), bool)
    out2[0, 0] = True                                # dummy outlet (drain mode)
    z2o, rep2 = E4.erode(z2, geom=geom2, protect=np.zeros((6, 8), np.uint8),
                         outlets=out2, params=dict(K=0.0, D=df, n_steps=2))
    v0 = float((z2 * geom2["area_km2"]).sum())
    v1 = float((z2o.astype(np.float64) * geom2["area_km2"]).sum())
    assert abs(v1 - v0) < 1e-6 * abs(v0), (v0, v1)
    assert np.array_equal(z2o[:, :3], z2[:, :3].astype(np.float32)), \
        "zero-D region (interior faces harmonic-0) must be static"
    return "K field: province-local incision, zero-K bit-exact; D field: " \
           "volume conserved, zero-D static; scalar control monotone"


def t19_orthogonal_regression_vs_v3():
    rng = np.random.default_rng(5)
    H, W = 32, 48
    z = rng.uniform(0, 800, (H, W)) + \
        np.linspace(600, 0, W)[None, :]
    protect = np.zeros((H, W), np.uint8)
    protect[rng.uniform(size=(H, W)) < 0.05] = 1
    outlets = np.zeros((H, W), bool)
    outlets[:, -1] = True
    params = dict(n_steps=4)
    z3, r3 = E3.erode(z, dy_km_row=0.5, dx_km_row=0.5, area_km2_row=0.25,
                      protect=protect, outlets=outlets, params=params)
    geom = E4.geom_from_rows(0.5, 0.5, 0.25, H, W)
    z4, r4 = E4.erode(z, geom=geom, protect=protect, outlets=outlets,
                      params=params)
    assert np.allclose(z3, z4, rtol=1e-6, atol=1e-4), \
        float(np.abs(z3.astype(np.float64) - z4).max())
    for s3, s4 in zip(r3["steps"], r4["steps"]):
        for k in ("eroded_m_km2", "deposited", "exported"):
            a, b = s3[k], s4[k]
            assert abs(a - b) <= max(1e-6 * abs(a), 1e-3), (k, a, b)
    assert np.array_equal(z4[protect.astype(bool)],
                          z[protect.astype(bool)].astype(np.float32))
    return f"orthogonal geometry reproduces v3 (max dz " \
           f"{float(np.abs(z3.astype(np.float64) - z4).max()):.2e} m)"


if __name__ == "__main__":
    results = []
    for t in (t16_sironia_diagonal_metric,
              t17_dt04_gate_catches_diffusion_inversion,
              t18_dt05_spatial_coefficients,
              t19_orthogonal_regression_vs_v3):
        results.append((t.__name__, t()))
    E4.require_compiled()
    for name, msg in results:
        print(f"PASS {name}: {msg}")
    print(f"ALL {len(results)} V4 FIXTURE GROUPS GREEN (compiled JIT)")
