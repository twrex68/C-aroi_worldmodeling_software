#!/usr/bin/env python3
"""
c1_l8_water_balance_v3.py -- v2 + the R75-2 CALIBRATION (one lever): the Earth anchor is swept over
the Priestley-Taylor coefficient alpha in [1.00, 1.26] (the published range for vegetated land);
alpha* is where the anchor's land runoff ratio reaches TARGET 0.35 (linear interpolation, rounded
to 0.01; refused if outside the range). Cearoi is then solved at alpha*. The sweep table and
Cearoi's result at 1.26 (for comparison) are both reported.

c1_l8_water_balance_v2.py -- v1 + (i) cearoi_hydro_v2 (glacier steady state: closes the 142-cell
permanent-snow budget error of a1), 15-yr spin-up; (ii) a FAIRER Earth anchor: each zonal row is
split into 5 sub-cells with P multipliers 0.3/0.6/1.0/1.4/1.7 (mean 1; the within-band spread
that makes runoff convex in P) and rain is seasonal where Earth's is (summer rain 5-25 deg,
winter rain 35 deg). a1's anchor fed band-mean, time-constant rain, which suppresses runoff by
aggregation (it still reproduced Fu w 2.68 vs Earth ~2.6).

c1_l8_water_balance_v1.py -- L8 stage A (R74-2): the 16-phase water balance on the CLIMATE grid
(656 x 1312), with the Earth anchor and the corrected-Fu check. Stage B (native sheets) reuses
the same kernel (cearoi_hydro_v1.bucket) with temperature lapsed to native elevation.

Inputs (F08 loader, production freeze v16 unless --freeze):
  air2d  T_surface_phases (16), elev, land, lat        -- l4_air2d_20260922_v4_r69_sth
  precip P_rate_phases (16, mm per 360 Ed), P_rate_annual, f_lake   -- l6_precip_20260922_v8_sth
Insolation: cearoi_hydro_v1.toa_phase_mean at S0 = 1303.9 x 1.002 = 1306.55 W/m2 (R69), the
air2d orbit (obliquity 24, e 0.0167, perihelion longitude 337.5), phases from perihelion.

Per phase: P_mm = P_rate x 38.75 / 360 (rate basis -> amount in one 38.75-Ed phase).

EARTH ANCHOR (the model-method rule): the SAME kernel on an approximate Earth land climatology
(declared table below: zonal annual T, seasonal half-range, annual P, land fraction; NH-shaped,
order-of-magnitude only) with Earth's orbit, year and S0 1361. Observed targets: global land
runoff ratio ~0.35-0.41 (Oki & Kanae 2006: 45,500 of 111,000 km3/yr), land ET ~60% of P,
Fu effective w ~2.6 (Zhang et al. 2004 global fit).

Outputs: rf1/l8_water_balance_20260923_v1_{tag}/water_balance_v1.npz + report.json + run.log.
"""
import argparse
import json
import math
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_climate_loader_v1 as CL
import cearoi_hydro_v3 as H
import cearoi_metric_v1 as M
import c1_greenhouse_tunes_v1 as EBM

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
S0 = EBM.S0_CEAROI * 1.002                      # R69 (1306.55 W/m2)
N_YEARS = 15

# approximate Earth land climatology (declared; anchoring only)
#   lat, annual T (C), seasonal half-range (C), annual P (mm/yr), land fraction of band
EARTH_TABLE = [(5, 26.0, 1.5, 2000, 0.23), (15, 25.0, 4.0, 1100, 0.26), (25, 22.0, 8.0, 500, 0.36),
               (35, 17.0, 11.0, 650, 0.43), (45, 9.0, 15.0, 700, 0.52), (55, 1.0, 19.0, 600, 0.57),
               (65, -7.0, 23.0, 450, 0.72), (75, -15.0, 22.0, 250, 0.40)]


class Tee:
    def __init__(self, p):
        self.f = open(p, "w", encoding="utf-8"); self.o = sys.stdout

    def write(self, s):
        self.o.write(s); self.f.write(s)

    def flush(self):
        self.o.flush(); self.f.flush()


TARGET_RR = 0.35
ALPHAS = [1.26, 1.22, 1.18, 1.14, 1.10, 1.06, 1.02, 1.00]


def earth_anchor(alpha=1.26):
    phase_d = 365.25 / 16
    lat = np.array([r[0] for r in EARTH_TABLE], float)
    Ra = H.toa_phase_mean(lat, 1361.0, obl=23.44, ecc=0.0167, peri=283.0)       # (16, n)
    # temperature peaks ~1 month after the insolation peak (declared lag 0.08 yr)
    ph = (np.arange(16) + 0.5) / 16
    Ra_n = Ra / Ra.max(0, keepdims=True)
    k_max = Ra.argmax(0)
    T = np.zeros((len(lat), 16), np.float32)
    for j, (la, Tm, A, P, fl) in enumerate(EARTH_TABLE):
        peak = (k_max[j] + 0.5) / 16 + 0.08
        T[j] = Tm + A * np.cos(2 * np.pi * (ph - peak))
    Pann = np.array([r[3] for r in EARTH_TABLE], float)
    # v2: rain seasonality (summer rain 5-25 deg, winter rain 35 deg) and 5 sub-cells per row
    SEAS = {5: 0.5, 15: 0.9, 25: 0.8, 35: -0.6, 45: 0.2, 55: 0.2, 65: 0.4, 75: 0.4}
    MULT = np.array([0.3, 0.6, 1.0, 1.4, 1.7])
    rowsP, rowsT, rowsRa, rowsPr, rowsW, rowJ = [], [], [], [], [], []
    for j, (la, Tm, A, P, fl) in enumerate(EARTH_TABLE):
        peak = (k_max[j] + 0.5) / 16
        shape = 1.0 + SEAS[la] * np.cos(2 * np.pi * (ph - peak))
        shape = shape / shape.mean()
        for m_ in MULT:
            rowsP.append(P * m_ * phase_d / 365.25 * shape)
            rowsT.append(T[j]); rowsRa.append(Ra[:, j]); rowsPr.append(P * m_ * 360.0 / 365.25)
            rowsW.append(np.cos(np.radians(la)) * fl / len(MULT)); rowJ.append(j)
    P_mm = np.array(rowsP, np.float32)
    run, aet, pet, swe, gl = H.bucket(P_mm, np.array(rowsT, np.float32), np.array(rowsRa, np.float32),
                                       np.array(rowsPr), np.zeros(len(rowsP)), np.zeros(len(rowsP), bool),
                                       N_YEARS, phase_d, 365.25, alpha)
    rowJ = np.array(rowJ); ww = np.array(rowsW)
    Rs, Es, PEs, Ps = run.sum(1), aet.sum(1), pet.sum(1), P_mm.sum(1)
    R = np.array([Rs[rowJ == j].mean() for j in range(len(lat))])
    E = np.array([Es[rowJ == j].mean() for j in range(len(lat))])
    PE = np.array([PEs[rowJ == j].mean() for j in range(len(lat))])
    w = np.cos(np.radians(lat)) * np.array([r[4] for r in EARTH_TABLE])
    rows = [dict(lat=float(la), P=float(p), PET=round(float(pe)), AET=round(float(e)), Q=round(float(r)),
                 QP=round(float(r / p), 3)) for la, p, pe, e, r in zip(lat, Pann, PE, E, R)]
    rr = float((R * w).sum() / (Pann * w).sum())
    er = float((E * w).sum() / (Pann * w).sum())
    wfit = H.fit_fu_w(PEs / Ps, Rs / Ps, ww)
    return dict(rows=rows, runoff_ratio=round(rr, 3), et_ratio=round(er, 3), fu_w=round(wfit, 2),
                targets=dict(runoff_ratio="0.35-0.41 (Oki & Kanae 2006)", et_ratio="~0.60",
                             fu_w="~2.6 (Zhang et al. 2004)"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    GEN = RF / f"l8_water_balance_20260923_v3_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    GEN.mkdir(parents=True)
    sys.stdout = Tee(GEN / "run.log")
    print("=" * 78)
    print("L8 STAGE A -- 16-phase water balance on the climate grid (R74-2)")
    print("=" * 78)
    A2, a2m = CL.load("air2d", purpose=a.purpose, freeze_path=FZ,
                      expect_keys=["T_surface_phases", "elev", "land", "lat"])
    PR, prm = CL.load("precip", purpose=a.purpose, freeze_path=FZ,
                      expect_keys=["P_rate_phases", "P_rate_annual", "f_lake", "land", "lat"])
    print(f"  air2d {a2m['version']} [{a2m['status']}]   precip {prm['version']} [{prm['status']}]")
    T = A2["T_surface_phases"].astype(np.float32)             # (16, R, C)
    elev = A2["elev"].astype(np.float64)
    land = A2["land"].astype(bool)
    lat = A2["lat"].astype(np.float64)
    assert np.array_equal(land, PR["land"]) and np.allclose(lat, PR["lat"])
    Prate = PR["P_rate_phases"].astype(np.float64)
    Pann = PR["P_rate_annual"].astype(np.float64)
    flake = PR["f_lake"].astype(np.float64)
    R_, C_ = land.shape
    Ra_lat = H.toa_phase_mean(lat, S0)                          # (16, R)
    print(f"  S0 {S0:.2f} W/m2; TOA annual mean at equator {Ra_lat[:, np.argmin(abs(lat))].mean():.1f} W/m2")

    water = land & (flake >= 0.5)
    soil = land & ~water
    idx = np.nonzero(land)
    N = idx[0].size
    P_mm = (Prate[:, idx[0], idx[1]].T * H.PHASE_D / 360.0).astype(np.float32).copy()
    Tl = T[:, idx[0], idx[1]].T.copy()
    Ra = Ra_lat[:, idx[0]].T.astype(np.float32).copy()
    # ---- R75-2 calibration on the Earth anchor ----------------------------------------
    sweep = []
    for al in ALPHAS:
        e_ = earth_anchor(al)
        sweep.append(dict(alpha=al, runoff_ratio=e_["runoff_ratio"], et_ratio=e_["et_ratio"], fu_w=e_["fu_w"]))
    print("  R75-2 Earth-anchor sweep (target runoff ratio %.2f):" % TARGET_RR)
    for r_ in sweep:
        print(f"    alpha {r_['alpha']:.2f}: runoff ratio {r_['runoff_ratio']:.3f}  ET ratio {r_['et_ratio']:.3f}  Fu w {r_['fu_w']}")
    al_ = np.array([r_["alpha"] for r_ in sweep]); rr_ = np.array([r_["runoff_ratio"] for r_ in sweep])
    o_ = np.argsort(rr_)
    if not (rr_.min() <= TARGET_RR <= rr_.max()):
        raise SystemExit(f"REFUSED: target {TARGET_RR} not reachable within alpha 1.00-1.26 (anchor spans {rr_.min()}-{rr_.max()})")
    ALPHA = round(float(np.interp(TARGET_RR, rr_[o_], al_[o_])), 2)
    print(f"  alpha* = {ALPHA:.2f}")
    base = H.bucket(P_mm, Tl, Ra, Pann[idx], elev[idx], water[idx], N_YEARS)
    t0 = time.time()
    run, aet, pet, swe, gl = H.bucket(P_mm, Tl, Ra, Pann[idx], elev[idx], water[idx], N_YEARS, H.PHASE_D, H.TAU_GL_D, ALPHA)
    print(f"  bucket: {N:,} land cells ({int(water.sum()):,} open water) x 16 phases x {N_YEARS} yr in {time.time()-t0:.0f} s")

    def grid(v):
        g = np.zeros((16, R_, C_), np.float32)
        g[:, idx[0], idx[1]] = v.T
        return g
    RUN, AET, PET, SWE = grid(run), grid(aet), grid(pet), grid(swe)
    P_year = (Prate * H.PHASE_D / 360.0).sum(0)                 # mm per Cearoi year
    Q_year, E_year, PE_year = RUN.sum(0), AET.sum(0), PET.sum(0)

    # ---- diagnostics ------------------------------------------------------------
    area = np.cos(np.radians(lat))[:, None] * np.ones((1, C_))
    s = soil
    wsum = lambda f, m: float((f * area)[m].sum() / area[m].sum())
    Pm, Qm, Em, PEm = wsum(P_year, s), wsum(Q_year, s), wsum(E_year, s), wsum(PE_year, s)
    budget = float(np.abs((P_year - Q_year - E_year)[s]).max())
    print(f"\n  LAND (soil cells, per Cearoi year of 620 Ed): P {Pm:.0f}  PET {PEm:.0f}  AET {Em:.0f}  Q {Qm:.0f} mm")
    print(f"  runoff ratio Q/P {Qm/Pm:.3f}   ET ratio {Em/Pm:.3f}   (Earth land ~0.41 / ~0.59)")
    print(f"  per 360 Ed (Koppen/Earth basis): P {Pm*360/620:.0f}  PET {PEm*360/620:.0f}  AET {Em*360/620:.0f}  Q {Qm*360/620:.0f} mm")
    print(f"  closure: max |P - Q - AET| over a periodic year {budget:.2f} mm (storage change must be ~0)")
    phi = np.where(s & (P_year > 0), PE_year / np.maximum(P_year, 1e-9), np.nan)
    qp = np.where(s & (P_year > 0), Q_year / np.maximum(P_year, 1e-9), np.nan)
    w_fit = H.fit_fu_w(phi[s], qp[s], area[s])
    print(f"  effective Fu w of the bucket (area-weighted fit) {w_fit:.2f}   (Earth ~2.6)")
    # dry and wet limits of the model's own output (F12's test, applied to the new law)
    bins = [(0, 0.5), (0.5, 1), (1, 2), (2, 5), (5, 20), (20, 1e9)]
    limits = []
    for lo, hi in bins:
        m = s & (phi >= lo) & (phi < hi)
        if m.any():
            limits.append(dict(phi=f"{lo}-{hi if hi < 1e8 else 'inf'}", cells=int(m.sum()),
                               QP_model=round(wsum(qp, m), 3),
                               QP_fu26=round(float(np.nanmean(H.fu_q_over_p(phi[m], 2.6))), 3)))
    print("  Q/P by aridity phi = PET/P (model vs Fu w=2.6):")
    for r in limits:
        print(f"    phi {r['phi']:>8s}: {r['cells']:>7,} cells  model {r['QP_model']:.3f}  Fu {r['QP_fu26']:.3f}")
    mono = all(limits[i]["QP_model"] >= limits[i + 1]["QP_model"] for i in range(len(limits) - 1))
    print(f"  runoff ratio falls monotonically toward the dry limit: {mono}")
    lake_net = float((Q_year * area)[water].sum() / area[water].sum()) if water.any() else 0.0
    print(f"  open water (lake cells): mean P - E {lake_net:.0f} mm per year")
    zon = []
    for b0 in range(-90, 90, 10):
        m = s & (lat[:, None] >= b0) & (lat[:, None] < b0 + 10)
        if m.sum() > 50:
            zon.append(dict(band=f"{b0}..{b0+10}", P=round(wsum(P_year, m)), PET=round(wsum(PE_year, m)),
                            AET=round(wsum(E_year, m)), Q=round(wsum(Q_year, m)),
                            SWE_max=round(float((SWE.max(0) * area)[m].sum() / area[m].sum()))))
    print("  zonal land means (mm per Cearoi year):")
    for z in zon:
        print(f"    {z['band']:>8s}  P {z['P']:>5}  PET {z['PET']:>5}  AET {z['AET']:>5}  Q {z['Q']:>5}  peak SWE {z['SWE_max']:>5}")
    GLY = np.zeros((R_, C_), np.float32)
    GLY[idx] = gl
    glac = float((gl.astype(float) > 1).sum())
    print(f"  cells with glacier release > 1 mm/yr: {int(glac):,}")

    ea = earth_anchor(ALPHA)
    s126 = soil[idx]
    q126 = float((base[0].sum(1)[s126] * np.cos(np.radians(lat[idx[0]]))[s126]).sum() /
                 (P_mm.sum(1)[s126] * np.cos(np.radians(lat[idx[0]]))[s126]).sum())
    print(f"  Cearoi land runoff ratio at alpha 1.26 (v2 numerics): {q126:.3f}  ->  at alpha* {ALPHA:.2f}: {Qm/Pm:.3f}")
    print("\n  EARTH ANCHOR (same kernel, Earth orbit/year/S0, approximate land climatology):")
    for r in ea["rows"]:
        print(f"    lat {r['lat']:>4.0f}: P {r['P']:>5.0f}  PET {r['PET']:>5}  AET {r['AET']:>5}  Q {r['Q']:>5}  Q/P {r['QP']:.3f}")
    print(f"    land runoff ratio {ea['runoff_ratio']} (obs 0.35-0.41); ET ratio {ea['et_ratio']} (~0.60); "
          f"Fu w {ea['fu_w']} (~2.6)")

    np.savez_compressed(GEN / "water_balance_v1.npz",
                        runoff_phases=RUN, aet_phases=AET, pet_phases=PET, swe_phases=SWE,
                        P_mm_phases=(Prate * H.PHASE_D / 360.0).astype(np.float32),
                        Q_year=Q_year.astype(np.float32), AET_year=E_year.astype(np.float32),
                        PET_year=PE_year.astype(np.float32), P_year=P_year.astype(np.float32),
                        glacier_release_year=GLY,
                        open_water=water, soil=soil, land=land, lat=lat, Ra_phases_lat=Ra_lat.astype(np.float32),
                        basis=np.array("mm per phase (38.75 Ed) for *_phases; mm per Cearoi year (620 Ed) for *_year; "
                                       "x 360/620 for the Koppen/Earth 360-Ed rate basis"))
    rep = dict(producer=Path(__file__).name, date=str(date.today()), tag=a.tag,
               authority="R74-2 (ADQ-42): 16-phase snow + soil bucket, Priestley-Taylor PET, Fu check",
               inputs=dict(air2d=a2m, precip=prm), S0=S0, n_years=N_YEARS, params=dict(H.PARAMS, alpha_pt=ALPHA),
               calibration=dict(rule="R75-2", target_runoff_ratio=TARGET_RR, alpha_star=ALPHA, sweep=sweep,
                                cearoi_runoff_ratio_at_1_26=q126),
               land=dict(P=Pm, PET=PEm, AET=Em, Q=Qm, runoff_ratio=Qm / Pm, et_ratio=Em / Pm,
                         fu_w_effective=w_fit, closure_max_mm=budget, dry_limit_monotone=mono),
               aridity_limits=limits, zonal=zon, open_water_P_minus_E=lake_net, earth_anchor=ea,
               declared=["no sublimation", "no lateral groundwater", "phase-mean T drives snow/melt",
                         "P is not lapse-adjusted (L6 orography already at 100 km)",
                         "open-water cells are f_lake >= 0.5 on the climate grid (native lakes in stage B)"])
    (GEN / "report.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    print(f"\nwrote {GEN.name}/water_balance_v1.npz")


if __name__ == "__main__":
    main()
