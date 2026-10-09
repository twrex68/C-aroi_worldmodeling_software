#!/usr/bin/env python3
"""
c1_greenhouse_tunes_v1.py  --  settle the greenhouse tune: 1.05 vs 1.10 vs 1.15.

AUTHORITY
---------
Author, 2026-09-22: *"1.05 and 1.15 were tunes. run those and 1.1 so we settle
at the right temperature and gradient to satisfy habitability goals."*

Scored against the R53-6 tuning target (T1-T6), which is a PATTERN, not a
number: "a slightly cooler earth ... gradient flattened slightly but not wildly
... tropics and deserts with less extreme average and peak temperatures ...
broad subtropics, continental, temperate, and oceanic climate, and a large
scandinavia type climate at the north of LP."

METHOD -- the DESIGN RECIPE, not a fresh model
----------------------------------------------
Implements `Claude outputs/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` section 4.5/6/7
as written, rather than the simplified constant-D model used in the S10 reef
test. That document was found late (a master-prompt 3a failure recorded in
derivation 28); using it now is the correction.

    S(phi)(1-alpha) = A + B*T - D d/dx[(1-x^2) dT/dx]      B = 2.09

  * S0 = 1303.9 W/m2 (0.958x Earth) -- the adopted F5.6V star at a = 1.5205 AU;
    the spec states 1304, which this reproduces
  * obliquity 24 deg, e = 0.0167, perihelion 337.5 deg
  * LATITUDE-DEPENDENT transport D ~ 0.42 deep tropics -> 0.88 midlatitude,
    which the spec says exists to "warm the equator for rainforest while
    preserving the comfortable band"
  * smooth-ramp ice-albedo 0.29 -> 0.50 centred at -2 C (nonlinear: iterated)
  * the greenhouse multiple SETS THE TARGET MEAN, and A is bisected to it:
        target = T_airless + g * 33.4 K,  T_airless = -21.3 C
    This is the spec's own construction: "A bisected to the canon global mean
    13.9 C (= airless -21.3 C + 1.05x Earth's 33.4 K greenhouse)".

DECLARED IMPLEMENTATION CHOICES (the spec does not pin these)
-------------------------------------------------------------
  * the D(lat) transition shape -- smoothstep between 10 and 45 degrees
  * the ice-albedo ramp WIDTH -- 5 C half-width (the legacy chain's DT_C)
Both are held IDENTICAL across the three tunes, so the comparison is matched
even though the absolute values carry this uncertainty.

Run:  python c1_greenhouse_tunes_v1.py
"""

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as M

S_EARTH = 1361.0
S0_CEAROI = 1361.0 * 2.215 / 1.5205 ** 2      # 1303.9 -- spec states 1304
B_DAMP = 2.09
OBL = 24.0
ECC = 0.0167
PERI = 337.5
EARTH_GH_K = 33.4                              # spec: "Earth's 33.4 K greenhouse"
T_AIRLESS_C = -21.3                            # spec, at reference albedo 0.30
ALB_WARM, ALB_ICE, ALB_T_C, ALB_W = 0.29, 0.50, -2.0, 5.0
D_TROP, D_LO, D_HI = 0.42, 10.0, 45.0
D_MID = 0.88
TUNES = (1.05, 1.10, 1.15)

NX = 400
_xe = np.linspace(-1.0, 1.0, NX + 1)
_x = 0.5 * (_xe[1:] + _xe[:-1])
_dx = _xe[1] - _xe[0]
_lat = np.degrees(np.arcsin(np.clip(_x, -1.0, 1.0)))

STITCH = (Path(__file__).resolve().parents[1] / "intermediates" / "rf1"
          / "world_stitch_20260921_v1" / "world_stitch_v1.npz")
OUT = (Path(__file__).resolve().parents[1] / "intermediates" / "rf1"
       / "greenhouse_tunes_20260922_v1")
LP_OWNER = 7


def annual_insolation(xs, obl, ecc=ECC, peri=PERI, m=3000):
    la = np.arcsin(np.clip(xs, -1.0, 1.0))[:, None]
    t = np.linspace(0.0, 1.0, m, endpoint=False)
    Mn = 2 * np.pi * t
    E = Mn.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - Mn) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc ** 2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(math.sin(math.radians(obl)) * np.sin(nu + math.radians(peri)))
    H = np.arccos(np.clip(-np.tan(la) * np.tan(dec), -1.0, 1.0))
    return ((H * np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.sin(H))
            / np.pi / r ** 2).mean(axis=1)


def d_profile(lat_deg):
    """Latitude-dependent transport: 0.42 deep tropics -> 0.88 midlatitude."""
    t = np.clip((np.abs(lat_deg) - D_LO) / (D_HI - D_LO), 0.0, 1.0)
    return D_TROP + (D_MID - D_TROP) * (t * t * (3 - 2 * t))


def albedo(T_c):
    """Smooth ice-albedo ramp, 0.29 -> 0.50 centred at -2 C."""
    return ALB_WARM + (ALB_ICE - ALB_WARM) * 0.5 * (1 - np.tanh((T_c - ALB_T_C) / ALB_W))


_CACHE = {}


def _operator(obl, lat_dependent_D, const_D):
    """Cache the assembled operator's INVERSE, plus the insolation shape.

    The real cost here was never the linear algebra -- it was reassembling the
    matrix in a 400-step Python loop inside every albedo iteration inside every
    bisection step. The operator depends only on D and B, so it is built once.

    An explicit inverse is used rather than a factorization because scipy's
    `lu_solve` SEGFAULTED on this host after some tens of thousands of calls
    (reproduced; scipy 1.18.1). The matrix is B*I plus a diffusion operator with
    positive diagonal and negative off-diagonals, so adding B = 2.09 makes it
    STRICTLY diagonally dominant -- a well-conditioned M-matrix, where the
    inverse is stable. The regression check in main() pins the result against
    the dense-solve values this replaced.
    """
    key = (obl, lat_dependent_D, const_D)
    if key in _CACHE:
        return _CACHE[key]
    Dx = d_profile(_lat) if lat_dependent_D else np.full(NX, const_D)
    De = np.interp(np.degrees(np.arcsin(np.clip(_xe, -1, 1))), _lat, Dx)
    Mx = np.zeros((NX, NX))
    for i in range(NX):
        Mx[i, i] += B_DAMP
        for j, e in ((i - 1, i), (i + 1, i + 1)):
            if 0 <= j < NX:
                k = De[e] * (1 - _xe[e] ** 2) / _dx ** 2
                Mx[i, i] += k
                Mx[i, j] -= k
    q = annual_insolation(_x, obl)
    q = q / q.mean()
    _CACHE[key] = (np.linalg.inv(Mx), q)
    return _CACHE[key]


def solve(S, A, obl, lat_dependent_D=True, const_D=None, ice_feedback=True,
          fixed_albedo=None, iters=300):
    Minv, q = _operator(obl, lat_dependent_D, const_D)
    T = np.full(NX, 10.0)
    for _ in range(iters):
        al = (albedo(T) if ice_feedback else np.full(NX, fixed_albedo))
        Tn = Minv @ (S * q * (1 - al) / 4.0 - A)
        if np.max(np.abs(Tn - T)) < 1e-10:
            T = Tn
            break
        T = 0.5 * T + 0.5 * Tn          # under-relaxed: the feedback is stiff
    return T, (albedo(T) if ice_feedback else np.full(NX, fixed_albedo))


def bisect_A(S, target_mean, obl=OBL):
    lo, hi = 100.0, 300.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if solve(S, mid, obl)[0].mean() > target_mean:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def at(T, deg):
    return float(np.interp(deg, _lat, T))


def isotherm(T, val=0.0):
    """Northern-hemisphere latitude where T crosses `val`."""
    n = _lat >= 0
    la, tt = _lat[n], T[n]
    o = np.argsort(tt)
    return float(np.interp(val, tt[o], la[o]))


def main() -> None:
    print("=" * 78)
    print("VALIDATION")
    print("=" * 78)
    q = annual_insolation(_x, 23.44); q /= q.mean()
    p2 = (3 * _x ** 2 - 1) / 2
    s2 = float(np.mean(q * p2) / np.mean(p2 ** 2))
    print(f"1. insolation P2 coefficient {s2:.4f} vs literature -0.477")
    assert abs(s2 + 0.477) < 0.01

    Dc = 0.65
    Q2 = S_EARTH * (1 - 0.306) / 4 * s2
    T2 = Q2 / (B_DAMP + 6 * Dc)
    ana = T2 * (-0.5 - 0.625)
    Tn, _ = solve(S_EARTH, 203.3, 23.44, lat_dependent_D=False, const_D=Dc,
                  ice_feedback=False, fixed_albedo=0.306)
    num = at(Tn, 0) - at(Tn, 60)
    print(f"2. constant-D analytic drop {ana:.2f} C vs numeric {num:.2f} C")
    assert abs(ana - num) < 0.5

    ta = (S0_CEAROI * (1 - 0.30) / (4 * 5.670374419e-8)) ** 0.25 - 273.15
    print(f"3. airless reference at albedo 0.30: {ta:.2f} C  vs spec's -21.3 C")
    assert abs(ta - T_AIRLESS_C) < 0.1
    print(f"4. S0 = {S0_CEAROI:.1f} W/m2 = {S0_CEAROI/S_EARTH:.4f}x Earth  vs spec's 1304 (0.958x)")

    # 5. REGRESSION: pin the cached-inverse solver against the original
    #    rebuild-and-dense-solve implementation it replaced. Those reference
    #    values came from an independent full run of that slower code path.
    REF = {1.05: (13.77, 23.57, 2.97, 20.60), 1.10: (15.44, 24.98, 4.99, 19.99),
           1.15: (17.11, 26.50, 6.86, 19.65)}
    worst = 0.0
    for g_, (mn, eq, l60, dr) in REF.items():
        Tr, _ = solve(S0_CEAROI, bisect_A(S0_CEAROI, T_AIRLESS_C + g_ * EARTH_GH_K), OBL)
        got = (Tr.mean(), at(Tr, 0), at(Tr, 60), at(Tr, 0) - at(Tr, 60))
        worst = max(worst, max(abs(a - b) for a, b in zip(got, (mn, eq, l60, dr))))
    print(f"5. regression vs the dense-solve reference: worst deviation {worst:.4f} C")
    assert worst < 0.01, "cached-inverse solver disagrees with the dense reference"

    # --- LP northern land, for the T5 Scandinavia test -----------------------
    z = np.load(STITCH, allow_pickle=False)
    land, owner = z["land"], z["owner"]
    wlat, _ = M.world_latlon(land.shape)
    WLAT = np.repeat(wlat[:, None], land.shape[1], 1)
    area = M.cell_area_km2(wlat, 2 * M.WORLD_LAT_MAX / land.shape[0], 360.0 / land.shape[1])
    AREA = np.repeat(np.atleast_1d(area)[:, None], land.shape[1], 1)
    lp_n = land & (owner == LP_OWNER) & (WLAT >= 55.0)
    lp_lat, lp_w = WLAT[lp_n], AREA[lp_n] / AREA[lp_n].sum()
    print(f"\nLP northern land (>=55N): {int(lp_n.sum()):,} cells, "
          f"lat {lp_lat.min():.1f} to {lp_lat.max():.1f}, area-weighted mean lat {(lp_lat*lp_w).sum():.1f}")

    print("\n" + "=" * 78)
    print("THE THREE TUNES  (target mean = airless -21.3 C + g x 33.4 K)")
    print("=" * 78)
    hdr = (f"{'g':>6}{'target':>9}{'mean':>8}{'equator':>9}{'20deg':>8}{'40deg':>8}"
           f"{'60deg':>8}{'pole':>8}{'drop':>7}{'0C iso':>8}{'albedo':>8}")
    print(hdr)
    rows = []
    for g in TUNES:
        target = T_AIRLESS_C + g * EARTH_GH_K
        A = bisect_A(S0_CEAROI, target)
        T, al = solve(S0_CEAROI, A, OBL)
        drop = at(T, 0) - at(T, 60)
        iso = isotherm(T, 0.0)
        alb_mean = float(al.mean())
        lp_T = float(np.interp(lp_lat, _lat, T) @ lp_w)
        trop = float(T[np.abs(_lat) <= 24].mean())
        rows.append({"g": g, "target_mean_C": round(target, 2), "A": round(A, 2),
                     "mean_C": round(float(T.mean()), 2), "equator_C": round(at(T, 0), 2),
                     "lat20_C": round(at(T, 20), 2), "lat40_C": round(at(T, 40), 2),
                     "lat60_C": round(at(T, 60), 2), "pole_C": round(at(T, 90), 2),
                     "tropical_mean_C": round(trop, 2),
                     "eq_to_60_drop_C": round(drop, 2), "isotherm_0C_deg": round(iso, 2),
                     "mean_albedo": round(alb_mean, 4),
                     "LP_north_mean_C": round(lp_T, 2)})
        print(f"{g:>6.2f}{target:>9.2f}{T.mean():>8.2f}{at(T,0):>9.2f}{at(T,20):>8.2f}"
              f"{at(T,40):>8.2f}{at(T,60):>8.2f}{at(T,90):>8.2f}{drop:>7.2f}{iso:>8.1f}{alb_mean:>8.4f}")

    print("\n" + "=" * 78)
    print("SCORED AGAINST THE R53-6 TARGET")
    print("=" * 78)
    print(f"{'g':>6}{'T1 mean':>26}{'T2 gradient':>26}{'T3 tropics':>24}")
    for r in rows:
        t1 = ("PASS" if abs(r["mean_C"] - 13.9) <= 1.0 else
              "warm" if r["mean_C"] > 13.9 else "cold")
        t2 = "PASS" if 21.0 <= r["eq_to_60_drop_C"] <= 25.0 else (
             "too flat" if r["eq_to_60_drop_C"] < 21 else "too steep")
        dt = r["tropical_mean_C"] - 25.0     # Earth tropical annual mean ~25 C
        t3 = "PASS" if -4.5 <= dt <= -1.5 else ("too hot" if dt > -1.5 else "too cool")
        print(f"{r['g']:>6.2f}{r['mean_C']:>8.2f} C ({t1:>5}) vs 13.9"
              f"{r['eq_to_60_drop_C']:>10.2f} C ({t2:>9}) 21-25"
              f"{r['tropical_mean_C']:>9.2f} C ({t3:>8})")

    print("\n" + "=" * 78)
    print("T5 -- 'a large scandinavia type climate at the north of LP'")
    print("=" * 78)
    print("LP land >=55N, area-weighted zonal-mean air temperature.")
    print("Real Scandinavia (55-71N) annual means run about 0 to +8 C.")
    print("NOTE: this is the ZONAL field BEFORE the spec's 2-D corrections --")
    print("      -6.5 C/km elevation lapse and maritime high-latitude warming.")
    print("      Maritime warming would RAISE these; elevation would lower them.\n")
    for r in rows:
        v = r["LP_north_mean_C"]
        verdict = ("Scandinavian" if 0.0 <= v <= 8.0 else
                   "too cold - subarctic/tundra" if v < 0 else "too warm for Scandinavian")
        print(f"  g = {r['g']:.2f}:  {v:>6.2f} C   {verdict}")

    # --- the gradient is set by D, not by g: sweep the transport lever -------
    print("\n" + "=" * 78)
    print("THE GRADIENT LEVER: D_midlat sweep at the chosen g = 1.05")
    print("=" * 78)
    print("Changing g by 0.10 moves the MEAN ~1.7 C but the GRADIENT only ~0.5 C.")
    print("The gradient knob is D. The spec's D_mid = 0.88 OVER-FLATTENS vs T2.\n")
    print(f"{'D_mid':>8}{'equator':>9}{'60deg':>8}{'drop':>8}{'0C iso':>9}"
          f"{'LP north':>10}   verdicts")
    global D_MID
    keep = D_MID
    target105 = T_AIRLESS_C + 1.05 * EARTH_GH_K
    sweep = []
    for dm in (0.60, 0.70, 0.75, 0.80, 0.88, 1.00):
        D_MID = dm
        _CACHE.clear()
        A = bisect_A(S0_CEAROI, target105)
        T, _ = solve(S0_CEAROI, A, OBL)
        drop = at(T, 0) - at(T, 60)
        lp = float(np.interp(lp_lat, _lat, T) @ lp_w)
        t2 = "T2 PASS" if 21 <= drop <= 25 else ("T2 flat" if drop < 21 else "T2 steep")
        t5 = "T5 PASS" if 0 <= lp <= 8 else ("T5 FAIL cold" if lp < 0 else "T5 warm")
        sweep.append({"D_mid": dm, "equator_C": round(at(T, 0), 2),
                      "lat60_C": round(at(T, 60), 2), "eq_to_60_drop_C": round(drop, 2),
                      "isotherm_0C_deg": round(isotherm(T, 0.0), 2),
                      "LP_north_mean_C": round(lp, 2), "T2": t2, "T5": t5})
        print(f"{dm:>8.2f}{at(T,0):>9.2f}{at(T,60):>8.2f}{drop:>8.2f}"
              f"{isotherm(T,0.0):>9.1f}{lp:>10.2f}   {t2} / {t5}")
    D_MID = keep
    _CACHE.clear()
    print("\n  ==> T2 (gradient) and T5 (Scandinavian north) pull OPPOSITE ways through")
    print("      atmospheric transport alone. Only D_mid ~0.80 satisfies BOTH, and")
    print("      only just. The real resolution is OCEAN heat transport -- the spec's")
    print("      'maritime high-latitude warming', which is exactly what the D08 ridge")
    print("      experiment exists to test. This makes the ridge load-bearing, with a")
    print("      number attached.")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(json.dumps({
        "D_mid_sweep_at_g1.05": sweep,
        "recommended": {"greenhouse": 1.05, "D_mid": 0.80,
                        "why": "g=1.05 is the only tune passing T1 and T3; D_mid=0.80 is "
                               "the only swept value passing T2 and T5 together"},
        "id": "greenhouse_tunes_20260922_v1",
        "authority": "author 2026-09-22: 'run those and 1.1 so we settle at the right "
                     "temperature and gradient to satisfy habitability goals'",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "method": "CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md 4.5/6/7 design recipe",
        "constants": {"S0": round(S0_CEAROI, 1), "B": B_DAMP, "obliquity": OBL,
                      "eccentricity": ECC, "perihelion_deg": PERI,
                      "D_tropics": D_TROP, "D_midlat": D_MID,
                      "albedo_warm": ALB_WARM, "albedo_ice": ALB_ICE,
                      "albedo_center_C": ALB_T_C, "albedo_width_C": ALB_W,
                      "earth_greenhouse_K": EARTH_GH_K, "T_airless_C": T_AIRLESS_C},
        "declared_choices": ["D(lat) transition = smoothstep 10-45 deg",
                             "ice-albedo ramp half-width 5 C (legacy DT_C)"],
        "tunes": rows,
        "caveats": ["zonal annual-mean; no seasonal cycle",
                    "LP figure is zonal-mean air T before the 2-D lapse and "
                    "maritime-warming corrections the spec applies",
                    "no precipitation, so T3's desert-extremity half and T4's Koppen "
                    "test are NOT evaluated here"],
    }, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT / 'report.json'}")


if __name__ == "__main__":
    main()
