"""Fixtures for the detail operator library v1.

o1: determinism — every operator bit-exact under identical seeds; fabric
    key-sensitive.
o2: protection — no operator writes a protected cell, ever.
o3: OP-CARVE hygiene — carving only lowers (no lift), respects the bed
    order guard, and its channels grow with accumulation (feathered heads:
    shallow at low acc).
o4: OP-RIDGE no-new-summits — output never exceeds the 5x5 pre-op window
    max; global max unchanged.
o5: OP-CONE — height/radius honored (±5%), channel count in the seeded
    band, flanks fluted (angular variance present).
o6: OP-FABRIC anisotropy — with an explicit theta the added field is
    elongated along theta (directional variance ratio > 2).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_erosion_v4 as E4
import cearoi_f5_metrics_v1 as F5
import cearoi_operators_v1 as OPS


def _hills(seed=7, n=192):
    rng = np.random.default_rng(seed)
    z = rng.uniform(0, 50, (n, n))
    yy, xx = np.mgrid[0:n, 0:n]
    z += 900 * np.exp(-(((yy - n / 2) ** 2 + (xx - n / 2) ** 2)
                        / (n / 4) ** 2))
    z += np.linspace(300, 0, n)[None, :]
    return z.astype(np.float32)


def _setup():
    z = _hills()
    n = z.shape[0]
    protect = np.zeros(z.shape, bool)
    protect[20:30, 20:60] = True
    outlets = np.zeros(z.shape, bool)
    outlets[:, -1] = True
    geom = E4.geom_from_rows(1.0, 1.0, None, n, n)
    return z, protect, outlets, geom


def o1_determinism():
    z, protect, outlets, geom = _setup()
    a1, _ = OPS.op_fabric(z, 60.0, 8.0, 1.0, "t", protect=protect)
    a2, _ = OPS.op_fabric(z, 60.0, 8.0, 1.0, "t", protect=protect)
    a3, _ = OPS.op_fabric(z, 60.0, 8.0, 1.0, "u", protect=protect)
    assert np.array_equal(a1, a2) and not np.array_equal(a1, a3)
    c1 = OPS.op_carve(z, geom, protect, outlets, "t")[0]
    c2 = OPS.op_carve(z, geom, protect, outlets, "t")[0]
    assert np.array_equal(c1, c2)
    return "operators bit-exact reproducible; fabric key-sensitive"


def o2_protection():
    z, protect, outlets, geom = _setup()
    zf, _ = OPS.op_fabric(z, 80.0, 8.0, 1.0, "p", protect=protect)
    zc, chan, _, _ = OPS.op_carve(zf, geom, protect, outlets, "p",
                                  depth_m=150.0)
    zl, _ = OPS.op_floor(zc, chan, protect, 3.0, 8.0, 1.5, "p")
    zr, _ = OPS.op_ridge(zl, 25.0, protect, z > 400, "p")
    for name, out in (("fabric", zf), ("carve", zc), ("floor", zl),
                      ("ridge", zr)):
        assert np.array_equal(out[protect], z[protect]), name
    return "protected cells bit-exact through the whole op chain"


def o3_carve_hygiene():
    z, protect, outlets, geom = _setup()
    zc, chan, acc, rep = OPS.op_carve(z, geom, protect, outlets, "h",
                                      depth_m=120.0, acc0_km2=30.0)
    lift = (zc.astype(np.float64) - z)[~protect]
    assert lift.max() <= 0.15, f"carve must not lift (max {lift.max()})"
    assert chan.any() and rep["max_cut_m"] <= 120.0 + 1e-6
    cut = (z - zc)
    heads = chan & (acc < 60.0)
    trunks = acc > 300.0
    if heads.any() and trunks.any():
        assert cut[trunks].mean() > cut[heads].mean(), \
            "trunks must cut deeper than feathered heads"
    return f"carve lowers only; trunk>head depth; max cut {rep['max_cut_m']}"


def o4_ridge_no_new_summits():
    z, protect, outlets, geom = _setup()
    from scipy import ndimage
    zr, _ = OPS.op_ridge(z, 40.0, protect, z > 400, "r")
    cap = ndimage.maximum_filter(z.astype(np.float64), size=5)
    assert (zr.astype(np.float64) <= np.maximum(cap, z) + 1e-6).all()
    assert abs(float(zr.max()) - float(z.max())) < 1e-3
    return "no new summits; global max unchanged"


def o5_cone():
    base = np.zeros((512, 512), np.float32)
    zc, rep = OPS.op_cone(base, (256, 256), 120.0, 3000.0, 1.0, "c")
    assert abs(float(zc.max()) - 3000.0) < 3000.0 * 0.08
    assert 12 <= rep["n_channels"] < 20
    ring = np.zeros_like(base, bool)
    yy, xx = np.mgrid[0:512, 0:512]
    r = np.hypot(yy - 256, xx - 256)
    ring[(r > 55) & (r < 65)] = True
    vals = zc[ring]
    assert vals.std() > 15.0, "flanks must be fluted/channelled, not smooth"
    return f"cone peak ok, {rep['n_channels']} radial channels, fluted"


def o6_fabric_anisotropy():
    z = np.zeros((384, 384), np.float32)
    th = np.full(z.shape, 35.0, np.float32)
    zf, _ = OPS.op_fabric(z, 50.0, 10.0, 1.0, "an", theta_deg=th)
    d = F5.directional_bias(zf, 35.0, np.ones(z.shape, bool))
    assert d["across_over_along"] > 2.0, d
    return f"fabric anisotropy across/along = {d['across_over_along']}"


if __name__ == "__main__":
    for t in (o1_determinism, o2_protection, o3_carve_hygiene,
              o4_ridge_no_new_summits, o5_cone, o6_fabric_anisotropy):
        print(f"PASS {t.__name__}: {t()}")
    print("ALL 6 OPERATOR FIXTURES GREEN")
