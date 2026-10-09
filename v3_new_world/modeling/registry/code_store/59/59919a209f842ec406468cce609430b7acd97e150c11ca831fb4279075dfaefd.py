#!/usr/bin/env python3
"""
c1_l4_air2d_v5.py  --  v4 + R81 LEVER C, SEASONAL SNOW ALBEDO on the LAND column (author, entry 55: "Seasonal only").
With --snow-wb <L8 stage A generation>, the land column's planetary albedo is no longer held at the annual ramp value;
it carries the L8 snow anomaly around it:
    alpha_land(lat, t) = ramp(T_ebm) + (ALB_ICE - ALB_WARM) * (f_snow(lat, t) - <f_snow>_q(lat))
    f_snow = zonal land-area share of snow cover, cover = clip(SWE / SWE_FULL, 0, 1), SWE_FULL = 40 mm w.e. (declared)
    <f_snow>_q = the insolation-weighted annual mean of f_snow at that latitude
so the ANNUAL absorbed shortwave per latitude is the ramp's EXACTLY. The system stays linear; the seasonal
time-mean still reproduces the annual solve (the v4 regression guard now also proves the lever energy-neutral), and
the R71-2 calibration stands. Snow reshapes the seasons only: brighter when snow lies, darker when it has gone.
The ocean column, the 2-D advection, the pin and the lapse are unchanged. Without --snow-wb it is v4.
Scoping: c1_l4_snow_albedo_scope_v1 (l4_snow_albedo_scope_20260924_v1_p2b): seasonal range +1.8 to +2.4 C at 35-75.

c1_l4_air2d_v4.py  --  (v4 = v3 + --freeze/--purpose, logic unchanged)  R66-6 physics item 3: the 2-D, 16-phase AIR temperature
field (maritime advection + elevation lapse), ported from ebm_2d_v20.

AUTHORITY
---------
Author (R66-6): "Finish the physics first" -- the ridge + f/H (done, R67) and
then the 2-D maritime air correction. R55's T5 metric was explicitly ZONAL air
"before the elevation lapse and maritime warming"; this is those two.

WHAT IS PORTED (S3a) -- ebm_2d_v20, with its three documented lessons kept
--------------------------------------------------------------------------
  u_air . grad(theta) + lambda_air theta = lambda_air T_local      (upwind)
  * lambda_air = U_REF / L_MAR = 10 m/s / 900 km, EARTH-CALIBRATED (maritime
    influence e-folds ~900 km inland at ~10 m/s); Cearoi's own winds then set
    the reach.
  * "THE AIR NEVER SAW THE OCEAN": over water T_local is THIS chain's SST
    field (coupled, with the overflow) plus the zonal ocean seasonal cycle.
  * "PINNED TO THE RIGHT TARGET": each phase's rows are offset onto the
    AREA-WEIGHTED land/ocean blend of the zonal seasonal profiles, never the
    ocean profile alone (the legacy's first run destroyed continentality that
    way). The zonal mean is the EBM's; the solve only REDISTRIBUTES.

WHAT IS NEW, AND DECLARED
-------------------------
* THE SEASONAL EBM. The R55 EBM is annual. The seasonal cycles are solved on
  the SAME operator (B = 2.09 + the latitude-dependent D, D_mid 0.80 per R66-5),
  the SAME A and Q_zonal as the coupled baseline (l4_ocean_ebm_couple v1
  bsea15), with implicit steps, C_ocean = rho cp 75 m and C_land = 2.0e7 J/m2/K
  (legacy ebm_v20). ALBEDO IS HELD at the coupled annual solution's per-latitude
  value, so the system is linear and the seasonal time-mean reproduces the
  annual solve EXACTLY -- a regression, and a guarantee nothing re-tunes. (The
  legacy's seasonal ice fraction is a feedback not carried here; declared.)
* PHASES are R51-2's: 16 equal-TIME windows from perihelion, matching winds v3.
* ELEVATION LAPSE -6.5 K/km (the build spec), applied over land AFTER the pin,
  because the EBM is a sea-level reference. Sea-level and surface fields are
  both written. South polar cap at D04's 500 m.

v2 CORRECTS TWO PORT ERRORS in v1, both a S3a miss -- the legacy had already
fixed them AFTER ebm_2d_v20, in its L7 v24 VERSION_LOG entry, and v1 ported the
pre-fix values:
  1. C_land = 2.0e7 FAILS THE EARTH BENCHMARK (legacy check_land_amplitude:
     71.6 C polar range on Earth vs an observed 30-35). The legacy adopted
     6.0e7. v1 gave Cearoi coasts a 43-54 C annual range (Bergen: 15). v2 uses
     6.0e7 AND reproduces the Earth benchmark in-script on THIS operator, so the
     constant is checked here rather than copied.
  2. The lapse belongs on the LAND LOCAL EQUILIBRIUM, before advection (legacy
     L7 v24: "applies to the land side of the local equilibrium in ebm_2d"),
     so air descending from a plateau carries its cold with it.

v3 (R69) = v2 + --coupled / --s0-scale / --tag, so the R69 star+greenhouse
candidate runs on its own coupled baseline. Defaults reproduce v2.

Run:  python c1_l4_air2d_v3.py --tag base
"""

import argparse
import json
import math
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, sparse
import subprocess
import sys

import cearoi_metric_v1 as M
import cearoi_climate_loader_v1 as CL
import c1_greenhouse_tunes_v1 as EBM
import c1_ocean_north_read_v1 as NR

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
COUPLED = RF / "l4_ocean_ebm_couple_20260922_v1_bsea15"

YEAR_S = 620.0 * 86400.0
N_PHASE, STEPS_PER_PHASE, N_ORBITS = 16, 40, 40
C_OCEAN, C_LAND = 1027.0 * 3990.0 * 75.0, 6.0e7    # legacy L7 v24 (Earth-benchmarked)
U_REF, L_MAR_KM = 10.0, 900.0
LAMBDA_AIR = U_REF / (L_MAR_KM * 1000.0)
LAPSE = 6.5e-3
POLAR_CAP_ELEV = 500.0            # D04
D_MID = 0.80                      # R66-5
T_FREEZE = -1.9
SOLVE_ONE = "; ".join([
    "import sys, numpy as np, scipy.sparse as sp",
    "from scipy.sparse.linalg import splu",
    "d, k = sys.argv[1], sys.argv[2]",
    "A = sp.load_npz(f'{d}/A_{k}.npz').tocsc()",
    "b = np.load(f'{d}/b_{k}.npy')",
    "np.save(f'{d}/phase_{k}.npy', splu(A).solve(b))"])


def insolation_series(nt, obl=None, ecc=None, peri=None):
    """Daily-mean insolation shape q(x, t) on the EBM grid, t from perihelion,
    normalised so its annual global mean is 1 (as EBM.annual_insolation)."""
    obl = EBM.OBL if obl is None else obl
    ecc = EBM.ECC if ecc is None else ecc
    peri = EBM.PERI if peri is None else peri
    t = (np.arange(nt) + 0.5) / nt
    Mn = 2 * np.pi * t
    E = Mn.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - Mn) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc ** 2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(math.sin(math.radians(obl)) * np.sin(nu + math.radians(peri)))
    la = np.arcsin(np.clip(EBM._x, -1, 1))[:, None]
    H = np.arccos(np.clip(-np.tan(la) * np.tan(dec)[None, :], -1, 1))
    q = (H * np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.sin(H)) / np.pi / r ** 2
    return q / q.mean(), np.mod(nu + math.radians(peri), 2 * np.pi)


def seasonal(C, alb, A, Qx, nt, S0=None, year_s=YEAR_S, obl=None, ecc=None, peri=None):
    """Implicit periodic seasonal solve on the EBM operator; returns T(x, t)."""
    Minv, _ = EBM._operator(EBM.OBL, True, None)
    Mx = np.linalg.inv(Minv)                      # B*I + diffusion, as assembled
    dt = year_s / nt
    step = np.linalg.inv(np.eye(EBM.NX) + (dt / C) * Mx)
    q, lam = insolation_series(nt, obl, ecc, peri)
    S0 = EBM.S0_CEAROI if S0 is None else S0
    F = S0 * q * (1 - (alb if alb.ndim == 2 else alb[:, None])) / 4.0 - A + Qx[:, None]      # v5: alb may be (NX, nt)
    T = np.linalg.solve(Mx, F.mean(1))            # start from the annual answer
    rec = np.zeros((EBM.NX, nt))
    for orbit in range(N_ORBITS):
        for k in range(nt):
            T = step @ (T + (dt / C) * F[:, k])
            if orbit == N_ORBITS - 1:
                rec[:, k] = T
    return rec, lam


def main():
    global COUPLED
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--coupled", default=str(COUPLED))
    ap.add_argument("--s0-scale", type=float, default=1.0)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--snow-wb", default=None, help="L8 stage A generation (swe_phases) -- lever C; default: v4")
    ap.add_argument("--swe-full", type=float, default=40.0, help="SWE (mm w.e.) at full snow cover")
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    COUPLED = Path(a.coupled)
    EBM.S0_CEAROI = EBM.S0_CEAROI * a.s0_scale
    GEN = RF / f"l4_air2d_20260924_v5_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    cz = np.load(COUPLED / "coupled_v1.npz")
    crep = json.loads((COUPLED / "report.json").read_text(encoding="utf-8"))
    SST = cz["SST"].astype(float)
    T_ebm, Qx, LAT = cz["T_ebm"].astype(float), cz["Q_zonal_ebm"].astype(float), cz["lat"]
    A = float(crep["A_after"])
    oc, oc_meta = CL.load("ocean_psi", purpose=a.purpose, freeze_path=FZ, expect_keys=["land"])
    land = oc["land"]; ocean = ~land
    w, w_meta = CL.load("winds", purpose=a.purpose, freeze_path=FZ, expect_keys=["u_phases", "v_phases", "lat"])
    st, st_meta = CL.load("world_stitch", purpose=a.purpose, freeze_path=FZ, expect_keys=["elev", "land", "owner"])
    MR, MC = SST.shape
    LA = np.repeat(LAT[:, None], MC, 1)
    print("=" * 78)
    print("2-D, 16-PHASE AIR TEMPERATURE -- maritime advection + elevation lapse")
    print("=" * 78)
    print(f"  baseline: {COUPLED.name} (D_mid {crep['D_mid'] if 'D_mid' in crep else 0.80}, "
          f"B_SEA {crep['B_SEA']}); A {A:.3f}; winds {w_meta['version']}")

    # ---- EARTH BENCHMARK of the land column (legacy check_land_amplitude) ----
    EBM.D_MID = D_MID; EBM._CACHE.clear()
    Minv_, _ = EBM._operator(EBM.OBL, True, None)
    Mx_ = np.linalg.inv(Minv_)
    qE, _ = insolation_series(720, 23.44, 0.0167, 0.0)
    fE = 1361.0 * qE.mean(1) * (1 - 0.30) / 4.0
    lo_, hi_ = 100.0, 300.0                        # bisect A so Earth's mean is 14.9 C
    for _ in range(70):
        mid = 0.5 * (lo_ + hi_)
        if np.linalg.solve(Mx_, fE - mid).mean() > 14.9:
            lo_ = mid
        else:
            hi_ = mid
    A_E = 0.5 * (lo_ + hi_)
    OBS = {(25, 40): "18-22", (40, 55): "25-30", (55, 70): "30-35", (70, 90): "30-35"}
    bench = {}
    print("  EARTH BENCHMARK, land column (same operator, Earth orbit, albedo 0.30):")
    for CL_ in (2.0e7, 6.0e7):
        recE, _ = seasonal(CL_, np.full(EBM.NX, 0.30), A_E, np.zeros(EBM.NX), 720,
                           S0=1361.0, year_s=365.25 * 86400.0, obl=23.44, ecc=0.0167, peri=0.0)
        row = {}
        for (a_, b_), ob in OBS.items():
            m = (np.abs(EBM._lat) >= a_) & (np.abs(EBM._lat) < b_)
            row[f"{a_}-{b_}"] = float((recE[m].max(1) - recE[m].min(1)).mean())
        bench[f"{CL_:.1e}"] = row
        print(f"    C_land {CL_:.1e}: " + "  ".join(
            f"{k} {v:5.1f} (obs {OBS[tuple(map(int, k.split('-')))]})" for k, v in row.items()))
    if bench["6.0e+07"]["55-70"] > 45.0:
        raise SystemExit("C_land 6.0e7 fails the Earth benchmark on this operator")

    # ---- seasonal EBM on the locked calibration ------------------------------
    alb = EBM.albedo(T_ebm)
    nt = N_PHASE * STEPS_PER_PHASE
    alb_land = alb
    snow_meta = None
    if a.snow_wb:                                   # v5: lever C, the seasonal snow anomaly on the land column
        wbz = np.load(RF / a.snow_wb / "water_balance_v1.npz")
        swe, lnd, lat_w8 = wbz["swe_phases"].astype(float), wbz["land"] & ~wbz["open_water"], wbz["lat"]
        cov = np.clip(swe / a.swe_full, 0.0, 1.0)
        nl = lnd.sum(1)
        f_row = (cov * lnd[None]).sum(2) / np.maximum(nl, 1)[None]
        o_ = np.argsort(lat_w8)
        f_ebm = np.array([np.interp(EBM._lat, lat_w8[o_], f_row[k][o_]) for k in range(N_PHASE)])     # (16, NX)
        has_land = np.interp(EBM._lat, lat_w8[o_], (nl[o_] > 0).astype(float)) > 0.5
        q_, _ = insolation_series(nt)
        fk = np.repeat(f_ebm.T, STEPS_PER_PHASE, axis=1)                                             # (NX, nt)
        f_q = (q_ * fk).mean(1) / q_.mean(1)
        dA = EBM.ALB_ICE - EBM.ALB_WARM
        alb_land = np.where(has_land[:, None], alb[:, None] + dA * (fk - f_q[:, None]), alb[:, None])
        neut = float(np.abs((q_ * (1 - alb_land)).mean(1) - q_.mean(1) * (1 - alb)).max())
        print(f"  LEVER C: seasonal snow albedo on the land column from {a.snow_wb} (SWE_FULL {a.swe_full:.0f} mm); "
              f"albedo range {alb_land.min():.3f}..{alb_land.max():.3f}; annual absorbed-shortwave change max {neut:.1e}")
        assert neut < 1e-9, "lever C is not energy-neutral"
        snow_meta = dict(snow_wb=a.snow_wb, swe_full_mm=a.swe_full, energy_neutral_max=neut,
                         albedo_min=float(alb_land.min()), albedo_max=float(alb_land.max()))
    rec_oc, lam = seasonal(C_OCEAN, alb, A, Qx, nt)
    rec_ld, _ = seasonal(C_LAND, alb_land, A, Qx, nt)
    reg_o = float(np.abs(rec_oc.mean(1) - T_ebm).max())
    reg_l = float(np.abs(rec_ld.mean(1) - T_ebm).max())
    print(f"  seasonal EBM regression: time-mean vs coupled annual solve  ocean {reg_o:.1e} C, "
          f"land {reg_l:.1e} C")
    if max(reg_o, reg_l) > 0.05:
        raise SystemExit("seasonal EBM does not reproduce the annual solve")
    ph_oc = rec_oc.reshape(EBM.NX, N_PHASE, STEPS_PER_PHASE).mean(2)
    ph_ld = rec_ld.reshape(EBM.NX, N_PHASE, STEPS_PER_PHASE).mean(2)
    lam_ph = lam.reshape(N_PHASE, STEPS_PER_PHASE)[:, STEPS_PER_PHASE // 2]
    dlam = np.degrees(np.angle(np.exp(1j * (lam_ph - w["solar_longitudes_rad"])))).max() \
        if "solar_longitudes_rad" in w.files else float("nan")
    print(f"  phase alignment with winds v3: max solar-longitude mismatch {abs(dlam):.2f} deg")
    for la_ in (60, 45, 20):
        i = int(np.argmin(np.abs(EBM._lat - la_)))
        print(f"    {la_}N zonal seasonal range: ocean {ph_oc[i].max()-ph_oc[i].min():5.1f} C, "
              f"land {ph_ld[i].max()-ph_ld[i].min():5.1f} C (1-D, no advection)")

    z2g = lambda prof: np.interp(LAT, EBM._lat, prof)
    f_land_row = land.mean(1)

    # ---- winds and elevation on the solver grid ------------------------------
    lat_w = w["lat"]
    lon_s = (np.arange(MC)) * 360.0 / MC

    def regrid(f2):
        Hs, Ws = f2.shape
        src_lon = np.arange(Ws) * 360.0 / Ws
        inlon = np.array([np.interp(lon_s, src_lon, f2[r], period=360.0) for r in range(Hs)])
        return np.array([np.interp(LAT, lat_w[::-1], inlon[::-1, c]) for c in range(MC)]).T

    elev_w = np.where(st["land"], st["elev"].astype(np.float32), 0.0)
    h, wv = elev_w.shape
    n_cap = int(round((90.0 - M.WORLD_LAT_MAX) * h / (2 * M.WORLD_LAT_MAX)))
    full = np.vstack([np.zeros((n_cap, wv), np.float32), elev_w,
                      np.full((n_cap, wv), POLAR_CAP_ELEV, np.float32)])
    elev = np.asarray(Image.fromarray(full, mode="F").resize((MC, MR), Image.BOX), float)
    elev = np.where(land, np.maximum(elev, 0.0), 0.0)
    print(f"  land elevation on the solver grid: mean {elev[land].mean():.0f} m, "
          f"p99 {np.percentile(elev[land], 99):.0f} m")

    R_M = M.RADIUS_KM * 1000.0
    dy = R_M * np.radians(180.0 / MR)
    dx = R_M * np.maximum(np.abs(np.cos(np.radians(LAT))), 5e-3) * np.radians(360.0 / MC)
    idx = np.arange(MR * MC).reshape(MR, MC)
    seas_oc = lambda k: z2g(ph_oc[:, k] - rec_oc.mean(1))[:, None]

    T_sl = np.zeros((N_PHASE, MR, MC), np.float32)
    offs, resids = [], []
    CKPT = RF / f"_ckpt_l4_air2d_20260924_v5_{a.tag}"
    CKPT.mkdir(exist_ok=True)
    mp_ok = True
    lapse_land = np.where(land, LAPSE * elev, 0.0)
    for k in range(N_PHASE):
        u, v = regrid(w["u_phases"][k]), regrid(w["v_phases"][k])
        rows, cols, vals = [], [], []
        for i in range(MR):
            for j in range(MC):
                kk = idx[i, j]; diag = LAMBDA_AIR
                uu, vv = u[i, j], v[i, j]
                if uu != 0:
                    c = abs(uu) / dx[i]; diag += c
                    rows.append(kk); cols.append(idx[i, (j - 1) % MC if uu > 0 else (j + 1) % MC]); vals.append(-c)
                if vv > 0 and i + 1 < MR:
                    c = vv / dy; diag += c; rows.append(kk); cols.append(idx[i + 1, j]); vals.append(-c)
                elif vv < 0 and i - 1 >= 0:
                    c = -vv / dy; diag += c; rows.append(kk); cols.append(idx[i - 1, j]); vals.append(-c)
                rows.append(kk); cols.append(kk); vals.append(diag)
        Aop = sparse.csc_matrix((vals, (rows, cols)), shape=(MR * MC, MR * MC))
        # v2: the lapse is on the land LOCAL EQUILIBRIUM, before advection
        Tl = np.where(ocean, SST + seas_oc(k), z2g(ph_ld[:, k])[:, None] - lapse_land)
        ck = CKPT / f"phase_{k:02d}.npy"
        b = (LAMBDA_AIR * Tl).ravel()
        if ck.exists():
            th = np.load(ck)
            res = float(np.abs(Aop @ th.ravel() - b).max() / np.abs(b).max())
        else:
            # ONE FACTORISATION PER PROCESS. In-process SuperLU segfaulted
            # after five 861k-cell factorisations (silent exit, no traceback),
            # and Jacobi-BiCGSTAB broke down (info -10) on the ill-conditioned
            # near-pole rows. A single splu has always been stable here, so
            # each phase is factorised in a FRESH subprocess, checkpointed, and
            # retried once. The residual is re-checked in this process.
            sparse.save_npz(CKPT / f"A_{k:02d}.npz", Aop)
            np.save(CKPT / f"b_{k:02d}.npy", b)
            for attempt in (1, 2):
                rc = subprocess.run([sys.executable, "-c", SOLVE_ONE, str(CKPT), f"{k:02d}"]).returncode
                if rc == 0 and ck.exists():
                    break
                print(f"    phase {k}: subprocess exit {rc} (attempt {attempt})", flush=True)
            else:
                raise SystemExit(f"phase {k}: factorisation failed twice")
            th = np.load(ck)
            res = float(np.abs(Aop @ th.ravel() - b).max() / np.abs(b).max())
            (CKPT / f"A_{k:02d}.npz").unlink(); (CKPT / f"b_{k:02d}.npy").unlink()
        th = th.reshape(MR, MC)
        resids.append(res)
        mp_ok &= bool(th.min() >= Tl.min() - 1e-6 and th.max() <= Tl.max() + 1e-6)
        target = f_land_row * z2g(ph_ld[:, k]) + (1 - f_land_row) * z2g(ph_oc[:, k])
        off = th.mean(1) - target
        T_sl[k] = th - off[:, None]
        offs.append(float(np.abs(off).max()))
        print(f"    phase {k:2d} (Ls {np.degrees(w['solar_longitudes_rad'][k]):5.1f}): "
              f"|u| p50 {np.median(np.hypot(u, v)):4.1f} m/s, zonal offset removed max {offs[-1]:.2f} C, residual {resids[-1]:.1e}",
              flush=True)
    print(f"  maximum principle {'HOLDS' if mp_ok else 'VIOLATED'} in every phase")

    # v2: T_sl already carries the lapse (it entered T_local). The pin puts the
    # rows back on the EBM's zonal blend, so the lapse redistributes around each
    # latitude circle -- plateaus colder, lowlands warmer -- and the global mean
    # stays on the locked target (the legacy's ordering, L7 v24).
    T_srf = T_sl
    ann = T_srf.mean(0)
    ann_sl = ann + lapse_land          # sea-level EQUIVALENT (lapse added back)
    cold, warm = T_srf.min(0), T_srf.max(0)

    # ---- reads ---------------------------------------------------------------
    own = NR.owner_on_solver_grid(MR, MC)
    d_coast = ndimage.distance_transform_edt(land) * dy / 1000.0      # km, N-S metric (approx)
    rep = {}
    print("\n  T5 -- LP northern land (>=55N), area-weighted:")
    ca = np.repeat(np.cos(np.radians(LAT))[:, None], MC, 1)
    lpn = land & (own == 7) & (LA >= 55)
    wts = ca[lpn]
    zonal_lp = float(np.average(z2g(T_ebm)[np.where(lpn)[0]], weights=wts))
    r = dict(zonal_air_R55_metric=zonal_lp,
             sea_level_equiv_2d=float(np.average(ann_sl[lpn], weights=wts)),
             surface_2d=float(np.average(ann[lpn], weights=wts)),
             coldest_phase=float(np.average(cold[lpn], weights=wts)),
             warmest_phase=float(np.average(warm[lpn], weights=wts)),
             frac_coldest_above_m3=float(np.average(cold[lpn] > -3.0, weights=wts)),
             frac_coldest_above_0=float(np.average(cold[lpn] > 0.0, weights=wts)),
             frac_warmest_above_10=float(np.average(warm[lpn] > 10.0, weights=wts)))
    rep["LP_north_land"] = r
    for k_, v_ in r.items():
        print(f"    {k_:26s} {v_:+7.2f}")
    print("    (Scandinavia 55-71N annual ~0 to +8; Bergen coldest month +1.5, warmest 15)")

    print("\n  NORTHERN SHIELD LAND, by distance from the coast (surface air, C):")
    print(f"    {'land':12s}{'band':>8}{'dist':>11}{'annual':>9}{'coldest':>9}{'warmest':>9}{'range':>8}")
    shields = {}
    for nm, code in (("L/P", 7), ("Sironia", 9), ("Maris", 8), ("Kal Torith", 3)):
        for lo, hi in ((55, 65), (65, 75)):
            for dlo, dhi in ((0, 150), (150, 500), (500, 9e9)):
                m = land & (own == code) & (LA >= lo) & (LA < hi) & (d_coast >= dlo) & (d_coast < dhi)
                if m.sum() < 5:
                    continue
                e = dict(annual=float(ann[m].mean()), coldest=float(cold[m].mean()),
                         warmest=float(warm[m].mean()), cells=int(m.sum()))
                shields[f"{nm} {lo}-{hi}N {int(dlo)}-{'' if dhi > 1e9 else int(dhi)}km"] = e
                print(f"    {nm:12s}{lo:>4}-{hi:<3}{int(dlo):>5}-{('' if dhi > 1e9 else str(int(dhi))):<5}"
                      f"{e['annual']:>+9.2f}{e['coldest']:>+9.2f}{e['warmest']:>+9.2f}"
                      f"{e['warmest']-e['coldest']:>8.1f}")
    rep["shields"] = shields

    print("\n  continentality (surface air range, land, by latitude band and inland distance):")
    BINS = ((0, 200), (200, 500), (500, 1000), (1000, 2000), (2000, 1e9))
    cont = {}
    for lo_d, hi_d in ((20, 40), (40, 55), (55, 65)):
        row = []
        for a_, b_ in BINS:
            m = land & (np.abs(LA) >= lo_d) & (np.abs(LA) < hi_d) & (d_coast >= a_) & (d_coast < b_)
            row.append(float((warm - cold)[m].mean()) if m.sum() > 50 else None)
        cont[f"{lo_d}-{hi_d}"] = row
        print(f"    {lo_d}-{hi_d:<4}" + "".join(f"{x:>9.1f}" if x is not None else f"{'-':>9}" for x in row))
    print("    Earth 40-55N: Bergen 15 (coast), Warsaw 22 (~500 km), Moscow 28 (~900 km), Omsk 38")
    rep["continentality"] = cont

    GEN.mkdir(parents=True)
    np.savez_compressed(GEN / "air2d_v1.npz", T_surface_phases=T_srf.astype(np.float32),
                        lapse_land=lapse_land.astype(np.float32),
                        T_annual=ann.astype(np.float32), T_coldest=cold.astype(np.float32),
                        T_warmest=warm.astype(np.float32), elev=elev.astype(np.float32),
                        land=land, lat=LAT, rec_ocean_phases=ph_oc.astype(np.float32),
                        rec_land_phases=ph_ld.astype(np.float32), lat_ebm=EBM._lat,
                        solar_longitudes_rad=w["solar_longitudes_rad"])
    (GEN / "report.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()), tag=a.tag, lever_c_snow_albedo=snow_meta,
        s0_scale=a.s0_scale, S0=EBM.S0_CEAROI,
        earth_benchmark_land_range=bench, earth_A=A_E,
        authority="R66-6 physics item 3 (ebm_2d_v20 port)",
        baseline=COUPLED.name, constants=dict(lambda_air=LAMBDA_AIR, U_ref=U_REF,
                                              L_maritime_km=L_MAR_KM, lapse_K_per_m=LAPSE,
                                              C_ocean=C_OCEAN, C_land=C_LAND, D_mid=D_MID,
                                              phases=N_PHASE, steps_per_phase=STEPS_PER_PHASE,
                                              orbits=N_ORBITS, polar_cap_elev_m=POLAR_CAP_ELEV),
        regression=dict(seasonal_mean_vs_annual_ocean=reg_o, land=reg_l),
        max_zonal_offset_removed=max(offs), maximum_principle=mp_ok,
        solver=dict(method="SuperLU, one factorisation per subprocess (in-process splu segfaulted; BiCGSTAB broke down)", max_rel_residual=max(resids)),
        declared=["albedo held at the coupled annual solution (no seasonal ice feedback)" if snow_meta is None else
                  "land column: seasonal L8 snow anomaly around the annual ramp, annual absorbed shortwave held (R81 lever C, "
                  "energy-neutral); ocean column held at the annual solution; zonal (no local 2-D snow term)",
                  "d_coast uses a grid EDT scaled by the N-S cell size (approximate east-west)"],
        reads=rep, input_graph=CL.provenance(FZ)), indent=1, default=float), encoding="utf-8")
    print(f"\nwrote {GEN.name}/")


if __name__ == "__main__":
    main()
