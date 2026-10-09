#!/usr/bin/env python3
"""
c1_warming_screen_v1.py  --  SCREENING: which forcing raises Cearoi's temperature
profile modestly (author, 2026-09-22: "bring temperatures up across the globe
modestly, 5-10%, to reduce the area of truly harsh winters and slightly increase
tropics"; candidates: brighten the star, or move to 1.4877 AU / 600-Ed year).

METHOD. The coupled baseline (D_mid 0.80, greenhouse 1.05, B_SEA 15, Q_zonal held)
is perturbed by ONE forcing at a time, with A held (so the mean is free to rise --
that is the point) and the ice-albedo feedback live:
  * STAR:  S0 x (1 + dL)              (brightening at fixed distance)
  * ORBIT: a = 1.4877 AU  ->  S0 x (1.5205/1.4877)^2, year 600.0 Ed
  * GREENHOUSE-TYPE: A - dA  (a year-round OLR reduction), dA matched to
    produce the same global-mean warming as a star case, for comparison.
Seasonal land and ocean columns are re-solved for each, and the per-latitude
change in the coldest and warmest phase is applied to the l4_air2d_v2 field to
ESTIMATE the land class shares.

THIS IS A SCREEN, not a result: the ocean circulation, overflow and 2-D solve are
not re-run (the zonal-shift transfer is approximate). The chosen option must be
run through the full chain before anything is adopted.
"""

import json
from pathlib import Path

import numpy as np

import c1_greenhouse_tunes_v1 as EBM
import c1_l4_air2d_v2 as AD

RF = AD.RF
OUT = RF / "warming_screen_20260922_v1"
AU0, AU1 = 1.5205, 1.4877


def annual(S0, A, Qx):
    Minv, q = EBM._operator(EBM.OBL, True, None)
    T = np.full(EBM.NX, 10.0)
    for _ in range(600):
        Tn = Minv @ (S0 * q * (1 - EBM.albedo(T)) / 4.0 - A + Qx)
        if np.max(np.abs(Tn - T)) < 1e-10:
            return Tn
        T = 0.5 * T + 0.5 * Tn
    return T


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    cz = np.load(RF / "l4_ocean_ebm_couple_20260922_v1_bsea15/coupled_v1.npz")
    rep = json.loads((RF / "l4_ocean_ebm_couple_20260922_v1_bsea15/report.json").read_text())
    Qx, A0 = cz["Q_zonal_ebm"].astype(float), float(rep["A_after"])
    EBM.D_MID = 0.80; EBM._CACHE.clear()
    S0 = EBM.S0_CEAROI
    le = EBM._lat
    z = np.load(RF / "l4_air2d_20260922_v2/air2d_v1.npz")
    land, lat = z["land"], z["lat"]
    c2, w2, a2 = z["T_coldest"].astype(float), z["T_warmest"].astype(float), z["T_annual"].astype(float)
    W = np.repeat(np.cos(np.radians(lat))[:, None], land.shape[1], 1)
    L = land & (np.abs(lat) < 84.4)[:, None]

    def cols(S, A, year_s):
        T = annual(S, A, Qx)
        alb = EBM.albedo(T)
        rl, _ = AD.seasonal(AD.C_LAND, alb, A, Qx, 640, S0=S, year_s=year_s)
        ph = rl.reshape(EBM.NX, 16, 40).mean(2)
        return T, ph.min(1), ph.max(1)

    T_b, cb, wb = cols(S0, A0, AD.YEAR_S)

    def shares(dc, dw, da):
        cc = c2 + np.interp(lat, le, dc)[:, None]
        ww = w2 + np.interp(lat, le, dw)[:, None]
        aa = a2 + np.interp(lat, le, da)[:, None]
        sh = lambda m: 100 * float(W[m & L].sum() / W[L].sum())
        return dict(A=sh(cc >= 18), C=sh((cc > -3) & (cc < 18) & (ww >= 10)),
                    D=sh((cc <= -3) & (ww >= 10)), E=sh(ww < 10),
                    harsh_below_m15=sh(cc < -15), land_annual=float(np.average(aa[L], weights=W[L])),
                    lp_north_annual=float(np.average(aa[L & (lat >= 55)[:, None]],
                                                     weights=W[L & (lat >= 55)[:, None]])))

    def row(name, S, A, year_s):
        T, cc, ww = cols(S, A, year_s)
        r = dict(case=name, S0=S, dS_pct=100 * (S / S0 - 1), A=A,
                 mean=float(T.mean()), dmean=float(T.mean() - T_b.mean()),
                 tropical=float(T[np.abs(le) <= 24].mean()), lat45=EBM.at(T, 45),
                 lat60=EBM.at(T, 60), drop_0_60=EBM.at(T, 0) - EBM.at(T, 60),
                 iso0=EBM.isotherm(T, 0.0),
                 cold45_land=float(np.interp(45, le, cc)), cold35_land=float(np.interp(35, le, cc)))
        r.update(shares(cc - cb, ww - wb, T - T_b))
        return r

    out = [row("baseline (L 2.215, 1.5205 AU, 620 Ed)", S0, A0, AD.YEAR_S)]
    for dl in (0.005, 0.010, 0.015, 0.020, 0.030):
        out.append(row(f"star +{100*dl:.1f}%  (L {2.215*(1+dl):.4f})", S0 * (1 + dl), A0, AD.YEAR_S))
    out.append(row("orbit 1.4877 AU (600 Ed)", S0 * (AU0 / AU1) ** 2, A0, AD.YEAR_S * 600.0 / 620.0))
    # greenhouse-type matched to the star +1% and +2% mean warmings
    for tgt in (out[2]["dmean"], out[4]["dmean"]):
        lo, hi = 0.0, 15.0
        for _ in range(50):
            m = 0.5 * (lo + hi)
            if annual(S0, A0 - m, Qx).mean() - T_b.mean() < tgt:
                lo = m
            else:
                hi = m
        out.append(row(f"greenhouse-type dA -{0.5*(lo+hi):.2f} W/m2 (matched +{tgt:.2f} C)",
                       S0, A0 - 0.5 * (lo + hi), AD.YEAR_S))

    hdr = f"{'case':46s}{'dS%':>6}{'mean':>7}{'dT':>6}{'trop':>7}{'45N':>6}{'60N':>6}{'drop':>6}{'0Ciso':>6}{'c35L':>6}{'c45L':>6}{'A%':>6}{'C%':>6}{'D%':>6}{'E%':>5}{'<-15':>6}{'LPn':>6}"
    print(hdr)
    for r in out:
        print(f"{r['case']:46s}{r['dS_pct']:>6.2f}{r['mean']:>7.2f}{r['dmean']:>+6.2f}{r['tropical']:>7.2f}"
              f"{r['lat45']:>6.2f}{r['lat60']:>6.2f}{r['drop_0_60']:>6.2f}{r['iso0']:>6.1f}"
              f"{r['cold35_land']:>+6.1f}{r['cold45_land']:>+6.1f}{r['A']:>6.1f}{r['C']:>6.1f}{r['D']:>6.1f}"
              f"{r['E']:>5.1f}{r['harsh_below_m15']:>6.1f}{r['lp_north_annual']:>+6.2f}")
    OUT.mkdir(parents=True)
    (OUT / "report.json").write_text(json.dumps(dict(
        producer="c1_warming_screen_v1.py", status="SCREEN - not adoptable without a full-chain run",
        cases=out), indent=1, default=float), encoding="utf-8")
    print(f"\nwrote {OUT.name}/")


if __name__ == "__main__":
    main()
