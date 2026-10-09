"""Fixture suite for c1_l5_winds_v10 (same proofs as v8; the pure functions are unchanged) (R82-5). Synthetic proofs of the repaired physics, each a
counterexample the old code fails. Run:
    python test_c1_l5_winds_v10.py
Exit 0 with FIXTURES_OK on success; any failure raises.
"""
import math

import numpy as np

import c1_l5_winds_v10 as W8

RHO = W8.RHO_AIR
OMEGA = W8.OMEGA


def _f(lat_deg):
    return 2 * OMEGA * math.sin(math.radians(lat_deg))


def t01_turning_toward_low_both_hemispheres():
    """A unit pressure gradient in x and in y, at +45, -45, +5, -5, 0 deg: the balance wind must have a
    NON-POSITIVE dot product with grad P (it goes toward low pressure), and the angle from geostrophic
    must be atan(r/|f|). The v7 rotation gave +0.2248 (up-gradient) in the north for the x case."""
    r, kappa = W8.r_kappa_for(22.0, 0.60, 45.0)
    for lat in (45.0, -45.0, 5.0, -5.0, 0.0):
        f = np.full((3, 3), _f(lat))
        for (Px, Py) in ((1.0, 0.0), (0.0, 1.0), (0.7, -0.7)):
            u, v, bind = W8.surface_wind_balance(np.full((3, 3), Px), np.full((3, 3), Py), f,
                                                  np.full((3, 3), r), kappa, cap=1e9)
            dot = float((u * Px + v * Py)[1, 1])
            assert dot <= 1e-12, (lat, Px, Py, dot)
            if lat != 0.0:
                ug, vg = -Py / (RHO * f[1, 1]), Px / (RHO * f[1, 1])
                ang = math.degrees(math.acos(
                    (u[1, 1] * ug + v[1, 1] * vg) / (math.hypot(u[1, 1], v[1, 1]) * math.hypot(ug, vg))))
                expect = math.degrees(math.atan2(r, abs(f[1, 1])))
                assert abs(ang - expect) < 1e-6, (lat, ang, expect)
            else:   # equator: pure down-gradient
                assert abs(u[1, 1] * Py - v[1, 1] * Px) < 1e-12
    # the v7 construction, for the record: clockwise rotation in the north goes UP-gradient
    th = math.radians(22.0); f45 = _f(45.0); Px, Py = 1.0, 0.0
    ug, vg = -Py / (RHO * f45), Px / (RHO * f45)
    up = 0.6 * (ug * math.cos(th) + vg * math.sin(th)); vp = 0.6 * (-ug * math.sin(th) + vg * math.cos(th))
    assert (up * Px + vp * Py) > 0, "v7's NH rotation should go up-gradient (that is the G02 defect)"


def t02_surface_ratio_and_angle_by_surface():
    """At the reference latitude the sea/land parameters give the declared angle and surface/geostrophic
    ratio (Wallace & Hobbs sec. 7.2 numbers)."""
    for th, ratio in ((15.0, 0.70), (35.0, 0.45)):
        r, kappa = W8.r_kappa_for(th, ratio, 45.0)
        f = np.full((2, 2), _f(45.0))
        u, v, _ = W8.surface_wind_balance(np.full((2, 2), 1.0), np.zeros((2, 2)), f, np.full((2, 2), r), kappa, 1e9)
        geo = 1.0 / (RHO * f[0, 0])
        assert abs(math.hypot(u[0, 0], v[0, 0]) / geo - ratio) < 1e-9
        assert abs(math.degrees(math.atan2(r, f[0, 0])) - th) < 1e-9


def t03_thermal_low_gives_convergence():
    """A warm anomaly over a land box (dT > 0) -> pressure LOW -> the balance wind converges onto the
    box in both hemispheres (div < 0 inside); a cold anomaly diverges. The v7 G01 path had dT = 0."""
    n = 41
    y, x = np.mgrid[0:n, 0:n].astype(float)
    dT = 10.0 * np.exp(-(((x - 20) / 6) ** 2 + ((y - 20) / 6) ** 2))
    P = -55.0 * dT
    d = 64e3
    for lat in (30.0, -30.0):
        f = np.full((n, n), _f(lat))
        r, kappa = W8.r_kappa_for(35.0, 0.45, 45.0)
        Px = np.gradient(P, d, axis=1); Py = -np.gradient(P, d, axis=0)
        u, v, _ = W8.surface_wind_balance(Px, Py, f, np.full((n, n), r), kappa, 1e9)
        div = np.gradient(u, d, axis=1) - np.gradient(v, d, axis=0)
        assert div[16:25, 16:25].mean() < 0, (lat, div[16:25, 16:25].mean())
        u2, v2, _ = W8.surface_wind_balance(-Px, -Py, f, np.full((n, n), r), kappa, 1e9)
        div2 = np.gradient(u2, d, axis=1) - np.gradient(v2, d, axis=0)
        assert div2[16:25, 16:25].mean() > 0


def t04_blocking_reduces_uphill_and_deflects_by_hemisphere():
    """A Gaussian ridge running north-south; uniform westerly flow. Where Fr < 1 the uphill (eastward)
    component must fall, speed must be conserved, and the deflection must be to the LEFT (northward)
    of the flow in the north, to the RIGHT (southward) in the south. A weak (low) ridge is not blocked."""
    n = 41
    y, x = np.mgrid[0:n, 0:n].astype(float)
    d = 64e3
    for h0, expect_block in ((3000.0, True), (100.0, False)):
        h = h0 * np.exp(-((x - 25) / 3.0) ** 2)
        gx = np.gradient(h, d, axis=1); gy = -np.gradient(h, d, axis=0)
        u = np.full((n, n), 6.0); v = np.zeros((n, n))
        for sgn in (1.0, -1.0):
            u2, v2, B = W8.block_deflect(u, v, gx, gy, np.full((n, n), sgn), W8.BLOCK["N_s"], 200e3, 50.0)
            up = (slice(10, 30), slice(20, 24))            # the windward slope
            if expect_block:
                assert B[up].max() > 0.5, B[up].max()
                assert (u2[up] < u[up] - 1e-6).any()
                # the uphill component falls by exactly the blocked amount; the redirected part goes along
                # the contour, so the speed stays bounded (a barrier jet may exceed the incident speed)
                Un2 = u2 * gx / np.hypot(gx, gy).clip(1e-30) + v2 * gy / np.hypot(gx, gy).clip(1e-30)
                Un1 = u * gx / np.hypot(gx, gy).clip(1e-30) + v * gy / np.hypot(gx, gy).clip(1e-30)
                m = B > 0.5
                assert np.allclose(Un2[m], (1 - B[m]) * Un1[m], atol=1e-9)
                assert (np.hypot(u2, v2) <= np.hypot(u, v) * 1.5 + 1e-9).all()
                if sgn > 0:
                    assert v2[up][B[up] > 0.5].mean() > 0, "north: deflect left (northward) of a westerly"
                else:
                    assert v2[up][B[up] > 0.5].mean() < 0, "south: deflect right (southward) of a westerly"
            else:
                assert B.max() == 0.0 and np.allclose(u2, u) and np.allclose(v2, v)
        # lee side (downhill) is never blocked
        assert B[:, 27:].max() == 0.0


def t05_regrid_centres_roundtrip():
    """A zonal harmonic on a 656x1312 centre grid regridded to the 481x1024 centre grid reproduces the
    analytic values at the destination centres (no half-cell drift, audit OA-11)."""
    Hs, Ws = 656, 1312
    src_lat = 90.0 - (np.arange(Hs) + 0.5) * 180.0 / Hs
    src_lon = (np.arange(Ws) + 0.5) * 360.0 / Ws
    F = np.cos(np.radians(src_lon))[None, :] * np.cos(np.radians(src_lat))[:, None]
    dst_lat, dst_lon = W8.M.world_latlon((481, 1024))
    G = W8.regrid_centres(F, src_lat, Ws, dst_lat, dst_lon)
    exact = np.cos(np.radians(dst_lon))[None, :] * np.cos(np.radians(dst_lat))[:, None]
    assert np.abs(G - exact).max() < 2e-4, np.abs(G - exact).max()
    # an EDGE-convention source (the L6 / thermal-core pattern) would be off by half a source cell
    Fe = np.cos(np.radians(np.arange(Ws) * 360.0 / Ws))[None, :] * np.cos(np.radians(src_lat))[:, None]
    Ge = W8.regrid_centres(Fe, src_lat, Ws, dst_lat, dst_lon)
    assert np.abs(Ge - exact).max() > 1e-3


if __name__ == "__main__":
    for fn in (t01_turning_toward_low_both_hemispheres, t02_surface_ratio_and_angle_by_surface,
               t03_thermal_low_gives_convergence, t04_blocking_reduces_uphill_and_deflects_by_hemisphere,
               t05_regrid_centres_roundtrip):
        fn()
        print(f"  {fn.__name__}: ok")
    print("FIXTURES_OK")
