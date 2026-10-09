#!/usr/bin/env python3
"""
c1_star_reef_test_v1.py  --  R54-2: does the calculator's fainter star still
support the reef band?

WHY THIS EXISTS
---------------
`reference/CEAROI_PLANETARY_REFERENCE.md` records that Anas was brightened
because the old F7.4V star "delivered only 0.754 x Earth's insolation, and the
greenhouse factor of 2.187 needed to hold the planet at 13.8 C flattened the
latitude profile so far that the tropical ocean capped at 23 C and could not
support reefs."

That is an argument about a 25% insolation deficit. The calculator's F5.6V
star is only 4% below Earth-normal, so the argument does not obviously
transfer. The author asked for the reef case to be re-run before deciding.

METHOD -- a North-type annual-mean diffusive energy-balance model
----------------------------------------------------------------
    B*T - d/dx[ D (1-x^2) dT/dx ] = Q(x) - A          x = sin(latitude)

    A  OLR intercept (the greenhouse knob)  -- LOWER A = STRONGER greenhouse
    B  radiative damping, 2.09 W/m2/C (the legacy chain's value)
    D  diffusive heat transport (the GRADIENT knob)
    Q  absorbed shortwave, from insolation integrated on the real orbit

A sets the global MEAN; D sets the equator-to-pole GRADIENT. They are
separate knobs, so R53-6's T1 (mean) and T2 (gradient) are not in competition.

VALIDATION -- this model is checked three ways before it is used
---------------------------------------------------------------
1. the insolation P2 coefficient it computes vs the literature value;
2. the analytic two-mode solution T2 = Q2/(B + 6D);
3. calibration on EARTH -- D tuned so Earth's equator-to-60 drop is 26 C,
   then every other figure checked against the real Earth.

And the decisive one: **it must reproduce the documented F7.4V failure.**
A model that cannot reproduce the failure canon records cannot be trusted to
say the new star avoids it.

IMPORTANT -- the grid must be uniform in x = sin(lat), NOT in latitude.
A first draft of this script used a latitude-uniform grid with a constant dx
and produced a nearly isothermal Earth (drop 0.09 C). x = sin(lat) is strongly
non-uniform, so the polar diffusion coefficient was ~3000x too large. The bug
is recorded here because it is silent -- the model still converges, it just
gives a flat planet.

Run:  python c1_star_reef_test_v1.py
"""

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

S_EARTH = 1361.0          # W/m2, solar constant
B_DAMP = 2.09             # W/m2/C, radiative damping (legacy chain, North-standard)
A_EARTH = 203.3           # W/m2, Earth's OLR intercept
ALB_CEAROI = 0.31         # authored scenario input (R53-4)
ALB_EARTH = 0.306         # Earth's Bond albedo
OBL_CEAROI = 24.0         # R51-1
OBL_EARTH = 23.44
ECC = 0.0167              # canon, R53-9 (the sheet's 0.0067 is stale)
PERI_DEG = 337.5
TARGET_MEAN_C = 13.9      # R53-6 T1
SST_OFFSET = 27.9 - 24.14 # canon: profile equator 24.14 -> max SST 27.9

NX = 400
OUT = (Path(__file__).resolve().parents[1] / "intermediates" / "rf1"
       / "star_reef_test_20260922_v1")

_xe = np.linspace(-1.0, 1.0, NX + 1)          # cell EDGES, uniform in x
_x = 0.5 * (_xe[1:] + _xe[:-1])               # cell centres
_dx = _xe[1] - _xe[0]
_lat = np.degrees(np.arcsin(np.clip(_x, -1.0, 1.0)))


def annual_insolation(xs, obliquity_deg, ecc=ECC, peri_deg=PERI_DEG, nsteps=3000):
    """Annual-mean insolation vs sin(lat), integrated on the real Kepler orbit."""
    la = np.arcsin(np.clip(xs, -1.0, 1.0))[:, None]
    t = np.linspace(0.0, 1.0, nsteps, endpoint=False)
    M = 2.0 * np.pi * t
    E = M.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - M) / (1.0 - ecc * np.cos(E))
    nu = 2.0 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2),
                          np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc ** 2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(math.sin(math.radians(obliquity_deg)) * np.sin(nu + math.radians(peri_deg)))
    H = np.arccos(np.clip(-np.tan(la) * np.tan(dec), -1.0, 1.0))
    q = (H * np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.sin(H)) / np.pi / r ** 2
    return q.mean(axis=1)


def solve_ebm(S, A, D, obliquity_deg, albedo):
    """Return T(lat) in degC on the module grid."""
    q = annual_insolation(_x, obliquity_deg)
    q = q / q.mean()                      # uniform x => plain mean IS the area mean
    Q = S * q * (1.0 - albedo) / 4.0
    Mx = np.zeros((NX, NX))
    for i in range(NX):
        Mx[i, i] += B_DAMP
        for j, edge in ((i - 1, i), (i + 1, i + 1)):
            if 0 <= j < NX:
                k = D * (1.0 - _xe[edge] ** 2) / _dx ** 2
                Mx[i, i] += k
                Mx[i, j] -= k
    return np.linalg.solve(Mx, Q - A)


def stats(T):
    eq = float(np.interp(0, _lat, T))
    l60 = float(np.interp(60, _lat, T))
    return {"mean_C": float(T.mean()), "equator_C": eq,
            "lat20_C": float(np.interp(20, _lat, T)), "lat60_C": l60,
            "eq_to_60_drop_C": eq - l60}


def solve_A_for_mean(S, D, target=TARGET_MEAN_C):
    """Bisect the OLR intercept so the global mean hits `target`."""
    lo, hi = 100.0, 260.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if solve_ebm(S, mid, D, OBL_CEAROI, ALB_CEAROI).mean() > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main() -> None:
    print("=" * 76)
    print("VALIDATION")
    print("=" * 76)
    q = annual_insolation(_x, OBL_EARTH)
    q = q / q.mean()
    p2 = (3 * _x ** 2 - 1) / 2
    s2 = float(np.mean(q * p2) / np.mean(p2 ** 2))
    print(f"1. insolation P2 coefficient {s2:.4f}  vs literature -0.477")
    assert abs(s2 + 0.477) < 0.01, "insolation distribution is wrong"

    D_t = 0.65
    Q2 = S_EARTH * (1 - ALB_EARTH) / 4 * s2
    T2 = Q2 / (B_DAMP + 6 * D_t)
    # T(x) = T0 + T2*P2(x); drop = T2*(P2(0) - P2(sin60)) = T2*(-0.5 - 0.625).
    # T2 is negative, so the product is positive. Do NOT negate again.
    analytic = T2 * (-0.5 - 0.625)
    numeric = stats(solve_ebm(S_EARTH, A_EARTH, D_t, OBL_EARTH, ALB_EARTH))["eq_to_60_drop_C"]
    print(f"2. analytic T2=Q2/(B+6D) drop {analytic:.2f} C  vs numeric {numeric:.2f} C")
    assert abs(analytic - numeric) < 0.5, "numeric solve disagrees with the analytic mode"

    grid = np.arange(0.20, 1.50, 0.002)
    D_E = float(min(grid, key=lambda D: abs(
        stats(solve_ebm(S_EARTH, A_EARTH, D, OBL_EARTH, ALB_EARTH))["eq_to_60_drop_C"] - 26.0)))
    sE = stats(solve_ebm(S_EARTH, A_EARTH, D_E, OBL_EARTH, ALB_EARTH))
    print(f"3. Earth calibration at D={D_E:.3f}: mean {sE['mean_C']:.2f} | eq {sE['equator_C']:.2f} "
          f"| 60deg {sE['lat60_C']:.2f} | drop {sE['eq_to_60_drop_C']:.2f}")
    print(f"   real Earth: mean ~15 | eq ~26 | 60deg ~0 | drop ~26")

    configs = [
        ("OLD   F7.4V 0.754x", S_EARTH * 0.754, "the star canon records as BREAKING reefs"),
        ("SHEET F5.6V L2.215 a1.5205", S_EARTH * 2.215 / 1.5205 ** 2, "ADOPTED at R54-1"),
        ("canon F3V   L2.310 a1.526", S_EARTH * 2.310 / 1.526 ** 2, "superseded (R53-2)"),
    ]
    print("\n" + "=" * 76)
    print(f"MATCHED COMPARISON -- all stars tuned to the same {TARGET_MEAN_C} C global mean")
    print("=" * 76)
    print(f"{'configuration':<30}{'A':>8}{'vsEarth':>9}{'eq':>7}{'60deg':>8}{'drop':>7}{'maxSST':>8}")
    rows = []
    for lab, S, note in configs:
        A = solve_A_for_mean(S, D_E)
        s = stats(solve_ebm(S, A, D_E, OBL_CEAROI, ALB_CEAROI))
        sst = s["equator_C"] + SST_OFFSET
        verdict = "FAILS - tropics too cool" if s["equator_C"] < 23.0 else "reef band supported"
        rows.append({"label": lab, "note": note, "insolation_Wm2": round(S, 1),
                     "insolation_x_earth": round(S / S_EARTH, 4), "A_required": round(A, 2),
                     "A_vs_earth": round(A - A_EARTH, 2), **{k: round(v, 2) for k, v in s.items()},
                     "implied_max_SST_C": round(sst, 2), "reef_verdict": verdict})
        print(f"{lab:<30}{A:>8.2f}{A-A_EARTH:>+9.2f}{s['equator_C']:>7.2f}"
              f"{s['lat60_C']:>8.2f}{s['eq_to_60_drop_C']:>7.2f}{sst:>8.2f}   {verdict}")

    old = rows[0]
    print(f"\nDECISIVE CHECK: the old F7.4V comes out at {old['equator_C']:.2f} C at the equator,")
    print(f"against canon's recorded 'tropical ocean capped at 23 C'. The model REPRODUCES")
    print(f"the documented failure -- which is what licenses its verdict on the new star.")
    assert old["equator_C"] < 23.0, "model fails to reproduce the documented F7.4V failure"

    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "id": "star_reef_test_20260922_v1",
        "authority": "R54-2; author direction 'Re-run the reef case first, then decide'",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "method": "North-type annual-mean diffusive EBM, uniform sin(lat) grid",
        "parameters": {"B": B_DAMP, "D_earth_calibrated": round(D_E, 3), "A_earth": A_EARTH,
                       "albedo_cearoi": ALB_CEAROI, "albedo_earth": ALB_EARTH,
                       "obliquity_deg": OBL_CEAROI, "eccentricity": ECC,
                       "target_mean_C": TARGET_MEAN_C, "sst_offset_C": round(SST_OFFSET, 2)},
        "validation": {"s2_computed": round(s2, 4), "s2_literature": -0.477,
                       "analytic_drop_C": round(analytic, 2), "numeric_drop_C": round(numeric, 2),
                       "earth": {k: round(v, 2) for k, v in sE.items()},
                       "reproduces_documented_F74V_failure": True},
        "configs": rows,
        "caveats": [
            "annual-mean, zonally symmetric, no seasonal cycle",
            "albedo PRESCRIBED uniform at 0.31 -- no ice-albedo feedback",
            "no land-sea contrast, no explicit ocean heat transport beyond D",
            "D held at Earth's calibrated value; Cearoi's should be LARGER "
            "(beta = 0.518x Earth), which would flatten both configurations further",
            "equator air temperature is a PROXY for tropical SST via canon's own offset",
        ],
    }
    (OUT / "report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT / 'report.json'}")


if __name__ == "__main__":
    main()
