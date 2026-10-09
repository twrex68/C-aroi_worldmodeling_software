#!/usr/bin/env python3
"""
c1_l4_snow_albedo_scope_v1.py -- SCOPING DIAGNOSTIC for R81 lever C (snow albedo into air2d). Produces no climate field.

air2d's seasonal EBM columns hold the planetary albedo at the coupled ANNUAL solution, EBM.albedo(T_ebm) -- a smooth
ice ramp 0.29 -> 0.50 centred at -2 C. That ramp is part of the locked R71-2 calibration (mean 14.40 C). Lever C
replaces it, on the LAND column only, by the L8 seasonal snow cover:

    alpha_land(lat, k) = ALB_WARM + (ALB_ICE - ALB_WARM) * f_snow(lat, k)
    f_snow = zonal land-area share of snow cover, cover = clip(SWE / SWE_FULL, 0, 1), SWE_FULL = 40 mm w.e. (declared)

Two variants are measured on the land column, same operator, same A and Q as air2d v4:
  FULL     the snow albedo as is -- the land column's annual mean is free to move (the calibration is reopened);
  NEUTRAL  rescaled per latitude so the ANNUAL absorbed shortwave equals the ramp's -- snow reshapes the seasons
           only, and the annual mean is held exactly (linear system), so the R71-2 calibration stands.
Reports per latitude band: the land-column annual-mean change and the seasonal-range change against the ramp, and
the implied global-mean change (land-fraction weighted, before 2-D advection).

    python c1_l4_snow_albedo_scope_v1.py --wb l8_water_balance_20260923_v2_p2b --tag p2b
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

import c1_greenhouse_tunes_v1 as EBM
import c1_l4_air2d_v4 as AIR

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
COUPLED = RF / "l4_ocean_ebm_couple_20260922_v3_r69_sth"
SWE_FULL = 40.0
BANDS = ((0, 20), (20, 35), (35, 45), (45, 55), (55, 65), (65, 75), (75, 90))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wb", required=True, help="L8 stage A generation (swe_phases)")
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    GEN = RF / f"l4_snow_albedo_scope_20260924_v1_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED: exists")
    cz = np.load(COUPLED / "coupled_v1.npz")
    crep = json.loads((COUPLED / "report.json").read_text(encoding="utf-8"))
    T_ebm, Qx = cz["T_ebm"].astype(float), cz["Q_zonal_ebm"].astype(float)
    A = float(crep["A_after"])
    EBM.S0_CEAROI = EBM.S0_CEAROI * float(crep["s0_scale"])          # R69 star (air2d r69_sth: 1.002)
    EBM.D_MID = AIR.D_MID; EBM._CACHE.clear()
    wb = np.load(RF / a.wb / "water_balance_v1.npz")
    swe, land, lat = wb["swe_phases"].astype(float), wb["land"] & ~wb["open_water"], wb["lat"]
    cov = np.clip(swe / SWE_FULL, 0.0, 1.0)
    nl = land.sum(1)
    f_row = np.where(nl[None] > 0, (cov * land[None]).sum(2) / np.maximum(nl, 1)[None], np.nan)   # (16, rows)
    # onto the EBM grid (lat_ebm descending? use interp on sorted)
    le = EBM._lat
    o = np.argsort(lat)
    f_ebm = np.array([np.interp(le, lat[o], np.nan_to_num(f_row[k][o], nan=0.0)) for k in range(16)])   # (16, NX)
    has_land = np.interp(le, lat[o], (nl[o] > 0).astype(float)) > 0.5
    alb_ramp = EBM.albedo(T_ebm)
    nt = AIR.N_PHASE * AIR.STEPS_PER_PHASE
    q, _ = AIR.insolation_series(nt)
    fk = np.repeat(f_ebm.T, AIR.STEPS_PER_PHASE, axis=1)                                          # (NX, nt)
    alb_full = np.where(has_land[:, None], EBM.ALB_WARM + (EBM.ALB_ICE - EBM.ALB_WARM) * fk, alb_ramp[:, None])
    # NEUTRAL: absorbed annual shortwave per latitude held at the ramp's
    abs_ramp = (q * (1 - alb_ramp[:, None])).mean(1)
    abs_full = (q * (1 - alb_full)).mean(1)
    # scale the snow deviation d = alb_full - mean-equivalent so mean_t q(1-alb) matches: alb_n = alb_full + c(lat)
    c = (abs_full - abs_ramp) / q.mean(1)
    alb_neut = np.clip(alb_full + c[:, None], 0.05, 0.9)

    def run(alb2d):
        Minv, _ = EBM._operator(EBM.OBL, True, None)
        Mx = np.linalg.inv(Minv)
        dt = AIR.YEAR_S / nt
        step = np.linalg.inv(np.eye(EBM.NX) + (dt / AIR.C_LAND) * Mx)
        F = EBM.S0_CEAROI * q * (1 - alb2d) / 4.0 - A + Qx[:, None]
        T = np.linalg.solve(Mx, F.mean(1))
        rec = np.zeros((EBM.NX, nt))
        for orbit in range(AIR.N_ORBITS):
            for k in range(nt):
                T = step @ (T + (dt / AIR.C_LAND) * F[:, k])
                if orbit == AIR.N_ORBITS - 1:
                    rec[:, k] = T
        return rec.reshape(EBM.NX, AIR.N_PHASE, AIR.STEPS_PER_PHASE).mean(2)

    base = run(np.repeat(alb_ramp[:, None], nt, 1))
    full = run(alb_full)
    neut = run(alb_neut)
    reg = float(np.abs(base.mean(1) - T_ebm).max())
    print(f"  regression (ramp, land column): {reg:.1e} C")
    w = np.abs(np.cos(np.radians(le)))
    fland = np.interp(le, lat[o], (nl[o] / land.shape[1]))
    out = {}
    print(f"  {'|lat|':8s}{'snow f max':>11}{'FULL dT_ann':>13}{'FULL d range':>14}{'NEUT dT_ann':>13}{'NEUT d range':>14}")
    for lo, hi in BANDS:
        m = has_land & (np.abs(le) >= lo) & (np.abs(le) < hi)
        if not m.any():
            continue
        ww = w[m] * fland[m]
        if ww.sum() == 0:
            continue
        av = lambda x: float((x[m] * ww).sum() / ww.sum())
        rng = lambda r: r.max(1) - r.min(1)
        row = dict(snow_frac_max=av(f_ebm.max(0)), full_dT_annual=av(full.mean(1) - base.mean(1)),
                   full_d_range=av(rng(full) - rng(base)), neutral_dT_annual=av(neut.mean(1) - base.mean(1)),
                   neutral_d_range=av(rng(neut) - rng(base)))
        out[f"{lo}-{hi}"] = row
        print(f"  {lo:>2}-{hi:<5}{row['snow_frac_max']:>11.2f}{row['full_dT_annual']:>+13.2f}{row['full_d_range']:>+14.2f}"
              f"{row['neutral_dT_annual']:>+13.2f}{row['neutral_d_range']:>+14.2f}")
    gw = w * fland
    g_full = float(((full.mean(1) - base.mean(1)) * gw).sum() / w.sum())
    g_neut = float(((neut.mean(1) - base.mean(1)) * gw).sum() / w.sum())
    print(f"  implied GLOBAL-mean change (land share, before advection): FULL {g_full:+.2f} C   NEUTRAL {g_neut:+.3f} C")
    GEN.mkdir(parents=True)
    (GEN / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), wb=a.wb,
        coupled=COUPLED.name, swe_full_mm=SWE_FULL, regression_ramp=reg, bands=out, global_full=g_full,
        global_neutral=g_neut), indent=1), encoding="utf-8")
    print(f"wrote {GEN.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
