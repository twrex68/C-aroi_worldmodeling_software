"""Fixtures for cearoi_erosion_v5 (Stage B, architecture §B). Run: python test_cearoi_erosion_v6.py [--lp-window]

F1 NULL REGRESSION: uplift None, ceiling None, acc_crit 0, stop None -> v5 == v4 bit-for-bit (z and every step
   record) on a synthetic rough block, and (--lp-window) on a 1024^2 LP window of the v13 heights with the
   re-pilot's protect/outlets/geometry and v14-style parameters (K field 4-6e-6, D 2e-3, dt 2e4, 10 steps).
   The full-sheet null is c1_erosion_v5_null_lp_v1.py.
F2 STEADY STATE: a one-row channel of N cells under uniform uplift U, no diffusion, no deposition, outlet at x=0:
   the trunk slope reaches the analytic S = U / (K' A^m) (n = 1) within 2% everywhere.
F3 CEILING: under strong uplift every movable cell stays <= the ceiling and cells at the cap equal it exactly.
F4 PROTECTION: protected cells are bit-identical under uplift + ceiling + incision + diffusion.
F5 ACC_CRIT: with acc_crit above the domain's total area there is no incision: z = z0 + n U dt exactly (D = 0).
F6 STOP: a stop callback ends the run at the requested step; the record carries crest p99 / mean / at-ceiling.
"""
import sys

import numpy as np

import cearoi_erosion_v4 as E4
import cearoi_erosion_v6 as E5
import cearoi_erosion_v5 as E5_prev


def rough_block(H=96, W=128, seed=7):
    rng = np.random.default_rng(seed)
    Y, X = np.mgrid[0:H, 0:W]
    z = 1500.0 * np.exp(-(((Y - H / 2) / (H / 3)) ** 2 + ((X - W / 2) / (W / 3)) ** 2)) + 30 * rng.standard_normal((H, W))
    out = np.zeros((H, W), bool)
    out[0, :] = out[-1, :] = out[:, 0] = out[:, -1] = True
    z[out] = 0.0
    prot = np.zeros((H, W), np.uint8)
    prot[40:46, 60:70] = 1
    geom = E4.geom_from_rows(2.0, 1.8, None, H, W)
    return z.astype(np.float32), geom, prot, out


def f1():
    z, geom, prot, out = rough_block()
    prm = dict(K=5e-6 * np.ones(z.shape), D=2e-3, n_steps=10, dt=2e4)
    a, ra = E4.erode(z, geom=geom, protect=prot, outlets=out, params=prm, fill_mode="drain")
    b, rb = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, fill_mode="drain")
    assert np.array_equal(a, b), "F1 synthetic: z differs"
    strip = lambda st: [{k: v for k, v in s.items() if k != "seconds"} for s in st]
    assert strip(ra["steps"]) == strip(rb["steps"]), "F1 synthetic: step records differ"
    assert "lem" not in rb
    print("F1 null regression (synthetic block, 10 steps): v5 == v4 bit-for-bit  OK")


def f1_lp_window():
    from pathlib import Path
    import cearoi_native_geom_v1 as G
    import cearoi_metric_v1 as M
    RF = Path(__file__).resolve().parents[3] / "v3_new_world/modeling/intermediates/rf1"
    hts = RF / "heights_v13_20260920_v3"
    z0 = np.load(hts / "lp_elev_v13.npy").astype(np.float32)
    aux = np.load(hts / "lp_elev_v13_aux.npz")
    pz = np.load(RF / "partition_20260920_v3/lp_partition.npz")
    cls, lake_id = pz["cls"], pz["lake_id"]
    y0, x0, n = 2600, 2600, 1024
    sl = (slice(y0, y0 + n), slice(x0, x0 + n))
    protect = ((aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0))[sl]
    outlets = np.isin(cls, (0, 1))[sl].copy()
    outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True     # the window edge drains
    nt = G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat = c0 + np.add.outer(cy * np.arange(y0, y0 + n, dtype=np.float64), cx * np.arange(x0, x0 + n, dtype=np.float64))
    WH, WW = nt.world_shape
    geom = E4.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    rng = np.random.default_rng(3)
    kf = (4e-6 + 2e-6 * rng.random((n, n)))
    prm = dict(K=kf, D=2.0e-3, n_steps=10, dt=2.0e4)
    z = z0[sl].copy()
    a, ra = E4.erode(z, geom=geom, protect=protect.astype(np.uint8), outlets=outlets, params=prm, fill_mode="drain")
    b, rb = E5.erode(z, geom=geom, protect=protect.astype(np.uint8), outlets=outlets, params=prm, fill_mode="drain")
    assert np.array_equal(a, b), "F1 LP window: z differs"
    print(f"F1 null regression (LP v13 window {n}^2 at ({y0},{x0}), v14-style K field, 10 steps): bit-for-bit  OK "
          f"(max change vs input {float(np.abs(a - z).max()):.2f} m)")


def f2():
    N, dx_km, U, K, m = 200, 2.0, 1e-3, 1e-2, 0.5
    z = np.zeros((1, N), np.float32)
    geom = E4.geom_from_rows(dx_km, dx_km, None, 1, N)
    out = np.zeros((1, N), bool); out[0, 0] = True
    prm = dict(K=K, illiriac_K_mult=1.0, D=0.0, n_steps=400, dt=1e5, Kc=1e6, S_dep=0.0)
    zo, rep = E5.erode(z, geom=geom, protect=np.zeros((1, N), np.uint8), outlets=out, params=prm,
                       uplift=np.full((1, N), U))
    zz = zo[0].astype(np.float64)
    A = geom["area_km2"][0] * np.arange(N, 0, -1)            # acc at x = area of cells x..N-1
    S_model = (zz[1:] - zz[:-1]) / (dx_km * 1000.0)
    S_true = U / (K * A[1:] ** m)
    err = np.abs(S_model / S_true - 1.0)
    assert err.max() < 0.02, f"F2 steady-state slope error {err.max():.4f}"
    print(f"F2 steady state (N={N}, U {U} m/yr, K {K}): max slope error {100 * err.max():.3f}% (< 2%)  OK; "
          f"relief {zz.max():.0f} m")


def f3_f4():
    z, geom, prot, out = rough_block()
    prot = (prot | out).astype(np.uint8)          # real callers protect the sea (outlets); v4 semantics otherwise
    ceil = np.full(z.shape, 1200.0)
    U = np.full(z.shape, 5e-3)
    prm = dict(K=1e-3, D=5e-3, n_steps=30, dt=1e5)
    zo, rep = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, ceiling=ceil)
    mv = (prot == 0) & ~out
    assert (zo[mv] <= 1200.0).all(), "F3 ceiling exceeded"
    atc = zo[mv] == np.float32(1200.0)
    assert atc.any(), "F3 fixture should reach the ceiling"
    assert np.array_equal(zo[prot > 0], z[prot > 0]), "F4 protected cells moved"
    assert np.array_equal(zo[out], z[out]), "F4 outlets moved"
    print(f"F3 ceiling: max movable {float(zo[mv].max()):.3f} m <= 1200, {int(atc.sum())} cells exactly at the cap  OK; "
          f"at-ceiling share (tracked) {rep['lem']['records'][-1]['at_ceiling_share']}")
    print("F4 protection + outlets bit-identical under uplift/ceiling/incision/diffusion  OK")


def f5():
    z, geom, prot, out = rough_block()
    U = np.full(z.shape, 1e-3)
    n = 5
    prm = dict(K=1e-2, D=0.0, n_steps=n, dt=1e5, Kc=1e6, S_dep=0.0)
    zo, rep = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=1e9)
    mv = (prot == 0) & ~out
    exp = z.astype(np.float64).copy()
    exp[mv] += n * 1e-3 * 1e5
    assert np.array_equal(zo, exp.astype(np.float32)), "F5 incision happened below acc_crit"
    zo2, _ = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=0.0)
    assert (zo2[mv] < zo[mv]).any()
    print("F5 acc_crit above total area: no incision (z = z0 + n U dt exactly); with acc_crit 0 it incises  OK")


def f6():
    z, geom, prot, out = rough_block()
    prm = dict(K=1e-3, D=5e-3, n_steps=50, dt=1e5)
    zo, rep = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=np.full(z.shape, 2e-3),
                       ceiling=np.full(z.shape, 3000.0), stop=lambda s, zz, rec: s >= 7)
    L = rep["lem"]
    assert L["stopped_at"] == 7 and L["steps_run"] == 7 and len(L["records"]) == 7
    r = L["records"][-1]
    assert {"crest_p99_m", "mean_m", "at_ceiling_share"} <= set(r)
    print(f"F6 stop at step 7  OK; last record {r}")


def f7():
    """v6: a per-cell acc_crit field equal to a scalar everywhere == the scalar path (v5) bit-for-bit; a field with
    +inf on a masked region gives no incision there only."""
    z, geom, prot, out = rough_block()
    prm = dict(K=1e-2, D=0.0, n_steps=5, dt=1e5, Kc=1e6, S_dep=0.0)
    U = np.full(z.shape, 1e-3)
    a, _ = E5_prev.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=10.0)
    b, _ = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=np.full(z.shape, 10.0))
    c, _ = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=10.0)
    assert np.array_equal(a, b) and np.array_equal(a, c), "F7 field != scalar"
    f = np.zeros(z.shape); f[:, :64] = 1e9
    d, _ = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=f)
    mv = (prot == 0) & ~out
    left = mv.copy(); left[:, 64:] = False
    exp = z.astype(np.float64) + 5 * 1e-3 * 1e5
    assert np.array_equal(d[left], exp.astype(np.float32)[left]), "F7 masked region incised"
    print("F7 acc_crit field: uniform field == scalar == v5 bit-for-bit; +inf region not incised  OK")


if __name__ == "__main__":
    f7()
    f1()
    if "--lp-window" in sys.argv:
        f1_lp_window()
    f2()
    f3_f4()
    f5()
    f6()
    print("ALL FIXTURES GREEN")
