#!/usr/bin/env python3
"""
c1_l6_recycling_diag_v1.py -- DIAGNOSTIC (R81 lever B Earth check): the LAND-RECYCLING RATIO of an L6 v10 run.
Rebuilds the exact v10 transport operator per phase and solves it with the LAND sources only (the ocean and lake
sources set to zero). By linearity M_land / M_total is the share of the column moisture that evaporated from land;
weighting by the run's precipitation gives the share of land precipitation recycled from land (Earth ~40%,
van der Ent et al. 2010). Same arguments as the v10 run being checked, plus --check <its generation folder>.
Writes rf1/l6_recycling_diag_20260924_v1_<tag>/ (report.json, recycling_v1.npz). Produces no climate field.

Built from c1_l6_precip_v10.py -- v9 + --land-et (pass-2 lever B, R81): LAND EVAPORATION from L8 replaces the fixed 40% land
recycling. With --land-et <stage A water_balance_v1.npz>, each land (non-lake) cell is a moisture SOURCE
esat(T) x beta_k x (1 - f_lake), with beta_k = AET_k / PET_k per phase from the L8 water balance (0 on snow). Oceans
(esat) and lakes (esat x f_lake) are unchanged. The land sink loses its recycling discount: lambda = 1/tau (+ the
orographic term), because recycling is now explicit. Without --land-et it is v9.

c1_l6_precip_v9.py -- v8 + --lake-field (pass-2 lever A, R81): the freshwater fraction f_lake comes from
L8's actual water bodies (c1_l8_lake_field_v1: ruled, standing, valley and terminal lakes at native resolution,
aggregated to this grid) instead of the box-resampled 64-km physics mask. f_lake enters exactly where v8 used it:
the evaporation source E = esat(T)(ocean + f_lake) and the lake-effect factor (1 + f_lake). Nothing else changes;
without --lake-field it is v8.

c1_l6_precip_v8.py  --  (v8 = v7 + ONE DEFECT FIX: the monsoon's ocean reference is the SURROUNDING
ocean (T_loc over ocean smoothed 500 km by normalized convolution, extrapolated inland), not the
single NEAREST ocean cell. The nearest-cell reference jumps across Voronoi boundaries between
coastal cells and printed straight radial 'spokes' in the rain field -- faint in L6 v6, strong once
upwelling made coastal SST patchy. Inherited from legacy NEAR_OC.)  --  S10 step 9: L6 precipitation on the new map, R69 baseline.

v6 = v3 (storm track at a fraction of the ITCZ) + the CIRCULATION LAG (R70-9, author:
"Consistent lag, full chain"): the ITCZ, storm-track and Hadley-descent shift is evaluated
at winds v4's lagged circulation longitudes (the thermal equator, 124 Ed behind the sun),
not at the instantaneous solar longitude. The winds (v4, via freeze) and the air field
(air2d on winds v4) already carry the lag, so L5 and L6 are now consistent.
(v4 = the convection post-process and v5 = the lag screen, both kept.)

v3 = v2 + ONE LEVER (R70-5, author: "Both, one at a time" -- storm track first): the
mid-latitude storm-track and subpolar peaks of P_base migrate at a FRACTION of the ITCZ
shift (--storm-frac), instead of rigidly with it. v2 moved the whole profile by the full
+/-15 deg, so the 50-deg storm track sat at 65 N in northern summer and 35-45 N lost its
storms (summer-dry climates on 31% of land against Earth ~3%). On Earth the storm track
migrates only a few degrees. The ITCZ term, f_itcz and the Hadley descent are unchanged.
Bracketed at 1/2 and 1/3; neither is tuned to a target.

v2 = v1 + ONE CHANGE (a defect found on the v1 review plate): the orographic terms used
CELL-SCALE (~30 km) terrain slopes, so noisy gradients alternated upslope/downslope cell by
cell and printed a speckle of <100 mm "desert" cells across every mountain belt. A rain
shadow acts over ~100 km, not one grid cell. Slopes are now taken from elevation smoothed
with a 100 km Gaussian (latitude-scaled). Nothing else changes; v1 is kept.

AUTHORITY: S10 plan step 9 (F11/D06, F07); author 2026-09-22: "begin".

PORTED (S3a) -- legacy l6_precip.py (v23 -> v26 monsoon), with its logged lessons
----------------------------------------------------------------------------------
    P = P_base(phi - phi_ITCZ) * f_moist * f_oro * f_ITCZ * f_sub * f_mon * (1 + f_lake)
  * f_moist from a SOLVED directional moisture field
        u.grad(M) + lambda M = E,    lambda = (1 - r)/tau + max(w_up, 0)/H_q
    tau 9.1 d (Earth: 25 kg/m2 / ~1000 mm/yr), land recycling r = 0.40, orographic
    rainout with H_q = 2.5 km; E = e_sat(T_surface) over water (v23 lessons: without
    recycling the planet was a desert; without rainout the rain shadow was 1.2x).
  * the ASYMMETRIC monsoon (v26): dT from the LOCAL-EQUILIBRIUM land-sea contrast, not
    the solved air field (its p90 is < 3 K and the gate never opens); wet 2.0 / dry 0.6,
    floor 0.4, reach 1500 km, dT0 5 K, dT_scale 15 K.
  * the subtropical trough counted ONCE (f_sub only; v23 found it counted twice).
  * spherical distances (KD-tree on unit vectors), air density x1.42/1.225 on uplift.
  * habitability bias kept and LOGGED: P_base mid-latitude peak 1500 mm/yr (Earth ~1000).

CHANGED, each named
-------------------
1. F07 REMOVED. The legacy multiplied the whole field by 980.6/land_mean (alpha 0.8784 in
   v24), restoring the old map's land-mean rainfall every run. There is NO rescale here.
   The value alpha would have taken is reported, pre and post.
2. THE UNITS OF P_base, stated. P_base is an Earth-analog zonal rainfall profile, so it is
   read as a RATE: mm per 360 Earth days, the Koppen basis. The legacy read it as mm per
   CEAROI year and then scaled by 360/620 for Koppen -- which, with alpha, made the Koppen
   rate 0.51 x P_base. Physically the rate is set by evaporation, i.e. by the surface
   energy balance; Cearoi's insolation is 0.96 x Earth and its temperatures are Earth-like,
   so an Earth-like RATE is the consistent reading. It is TESTED, not asserted: the global
   area-mean rate is reported against Earth's ~986 mm per 360 d.
3. 16 PHASES (R51-2) with the per-phase winds v3 (the legacy had one annual wind field,
   so its monsoon could not reverse the flow). The moisture operator is per phase.
4. ITCZ migration +/-15 deg as sin(solar longitude) -- the SAME placement L5 v3 uses.
5. FRESHWATER from the physics mask (f_lake, fraction-aware), as an evaporation source
   and for the lake-proximity term; the class fractions in L7 exclude it.
6. Surface temperature from l4_air2d (R69): lapse already on land.
7. One SuperLU factorisation per SUBPROCESS (in-process splu segfaults on this host after
   several 861k-cell factorisations; see derivation 36).

Run:  python c1_l6_precip_v1.py
"""

import argparse
import json
import math
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, sparse
from scipy.spatial import cKDTree

import cearoi_metric_v1 as M
import cearoi_climate_loader_v1 as CL
import c1_ocean_north_read_v1 as NR

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SLOPE_SMOOTH_KM = 100.0

N_PHASE, PHASE_ED, YEAR_ED, KOPPEN_YEAR_ED = 16, 38.75, 620.0, 360.0
TAU_RAIN_S = 9.1 * 86400.0
RECYCLE, H_Q_M = 0.40, 2500.0
RHO_A_CE, RHO_A_EARTH = 1.420, 1.225
ORO_CAP, ORO_AMP = 0.05, 0.8
L_LAKE_KM, LAKE_AMP = 300.0, 0.30
ITCZ_AMP, HADLEY_DESC = 15.0, 21.3
M_FLOOR, M_CEIL = 0.15, 1.30
A_MON_WET, A_MON_DRY, MON_FLOOR = 2.0, 0.6, 0.4
DT0_MON, DTS_MON, L_MON_KM = 5.0, 15.0, 1500.0
LEGACY_CANON_PANN = 980.6
REF_KM = 500.0                       # v8: monsoon ocean-reference smoothing
EARTH_GLOBAL_RATE = 1000.0 * 360.0 / 365.25     # mm per 360 Earth days

SOLVE_ONE = "; ".join([
    "import sys, numpy as np, scipy.sparse as sp",
    "from scipy.sparse.linalg import splu",
    "d, k = sys.argv[1], sys.argv[2]",
    "A = sp.load_npz(f'{d}/A_{k}.npz').tocsc()",
    "b = np.load(f'{d}/b_{k}.npy')",
    "np.save(f'{d}/M_{k}.npy', splu(A).solve(b))"])


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8"); self.o = sys.stdout

    def write(self, s):
        self.o.write(s); self.f.write(s); self.f.flush()

    def flush(self):
        self.o.flush(); self.f.flush()


def esat(T):
    return 6.112 * np.exp(17.67 * T / (T + 243.5))


def p_base(lat, shift, shift_st):
    """v3: the ITCZ term follows `shift`; the storm-track and subpolar peaks follow `shift_st`."""
    la = np.abs(lat - shift_st)
    p = 2500.0 * np.exp(-((lat - shift) / 8.0) ** 2)
    p += 1500.0 * np.exp(-((la - 50.0) / 16.0) ** 2)      # habitability-biased (Earth ~1000)
    p += 400.0 * np.exp(-((la - 62.0) / 10.0) ** 2)
    p += 500.0
    return np.clip(p, 50.0, 3500.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--storm-frac", type=float, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--lake-field", default=None, help="L8 lake field npz (lever A); default: physics mask (= v8)")
    ap.add_argument("--land-et", required=True, help="the L8 stage A water_balance_v1.npz the checked run used")
    ap.add_argument("--check", required=True, help="the L6 v10 generation folder name being checked")
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    GEN = RF / f"l6_recycling_diag_20260924_v1_{a.tag}"
    CHK = np.load(RF / a.check / "l6_precip_v1.npz")
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    GEN.mkdir(parents=True)
    sys.stdout = Tee(GEN / "run.log")
    print("=" * 78)
    print(f"L6 PRECIPITATION v8 -- storm {a.storm_frac} x ITCZ, lagged circulation, smoothed monsoon reference")
    print("=" * 78)
    A2, a2m = CL.load("air2d", purpose=a.purpose, freeze_path=FZ,
                      expect_keys=["T_surface_phases", "rec_ocean_phases", "rec_land_phases",
                                   "lapse_land", "elev", "land", "lat", "lat_ebm"])
    CP, cpm = CL.load("climate_coupled", purpose=a.purpose, freeze_path=FZ, expect_keys=["SST"])
    W, wm = CL.load("winds", purpose=a.purpose, freeze_path=FZ, expect_keys=["u_phases", "v_phases", "lat",
                                                          "solar_longitudes_rad",
                                                          "circulation_longitudes_rad"])
    PM, pmm = CL.load("physics_mask", purpose=a.purpose, freeze_path=FZ, expect_keys=["f_lake"])
    for nm, m_ in (("air2d", a2m), ("climate_coupled", cpm), ("winds", wm), ("physics_mask", pmm)):
        print(f"  F08 {nm:16s} {m_['version']} [{m_['status']}] {m_['sha256'][:12]}")
    T_ph = A2["T_surface_phases"].astype(float)
    land, LAT, elev = A2["land"], A2["lat"], A2["elev"].astype(float)
    le, ro, rl = A2["lat_ebm"], A2["rec_ocean_phases"].astype(float), A2["rec_land_phases"].astype(float)
    lapse = A2["lapse_land"].astype(float)
    SST = CP["SST"].astype(float)
    ocean = ~land
    MR, MC = land.shape
    lams = W["solar_longitudes_rad"]
    lams_circ = W["circulation_longitudes_rad"]      # v6: the lagged circulation
    R_M = M.RADIUS_KM * 1000.0
    dy = R_M * np.radians(180.0 / MR)
    dx = R_M * np.maximum(np.abs(np.cos(np.radians(LAT))), 5e-3) * np.radians(360.0 / MC)
    ca = (R_M ** 2) * np.radians(360.0 / MC) * np.abs(
        np.sin(np.radians(LAT + 90.0 / MR)) - np.sin(np.radians(LAT - 90.0 / MR)))
    AR = np.repeat(ca[:, None], MC, 1)
    lon = np.arange(MC) * 360.0 / MC

    # freshwater fraction onto the solver grid (world frame -> full sphere -> BOX)
    fl = PM["f_lake"].astype(np.float32)
    h, wv = fl.shape
    n_cap = int(round((90.0 - M.WORLD_LAT_MAX) * h / (2 * M.WORLD_LAT_MAX)))
    fl = np.vstack([np.zeros((n_cap, wv), np.float32), fl, np.zeros((n_cap, wv), np.float32)])
    f_lake = np.asarray(Image.fromarray(fl, mode="F").resize((MC, MR), Image.BOX), float)
    f_lake = np.where(land, np.clip(f_lake, 0, 1), 0.0)
    if a.lake_field:
        f_pm = f_lake
        f_lake = np.where(land, np.clip(np.load(a.lake_field)["f_lake"].astype(float), 0, 1), 0.0)
        print(f"  LEVER A: f_lake from {Path(a.lake_field).parent.name} (physics-mask field kept for comparison: "
              f"{100*float((AR*f_pm).sum()/AR[land].sum()):.2f}% of land)")
    lake = f_lake > 0.3
    beta_ph = None
    if a.land_et:
        wbz = np.load(a.land_et)
        aet_, pet_ = wbz["aet_phases"].astype(float), wbz["pet_phases"].astype(float)
        assert aet_.shape == (N_PHASE, MR, MC), aet_.shape
        beta_ph = np.where(pet_ > 1e-6, np.clip(aet_ / np.maximum(pet_, 1e-6), 0.0, 1.0), 0.0)
        beta_ph = np.where(land[None] & (f_lake[None] < 1.0), beta_ph, 0.0)
        wl = land & (f_lake < 0.5)
        print(f"  LEVER B: land evaporation source from {Path(a.land_et).parent.name}; annual-mean beta over land "
              f"{float((beta_ph.mean(0) * AR)[wl].sum() / AR[wl].sum()):.3f}; land recycling discount removed")
    print(f"  freshwater: {100*float((AR*f_lake).sum()/AR[land].sum()):.2f}% of land area "
          f"(lake cells >30%: {int(lake.sum())})")

    def regrid(f2):
        Hs, Ws = f2.shape
        src = np.arange(Ws) * 360.0 / Ws
        inl = np.array([np.interp(lon, src, f2[r], period=360.0) for r in range(Hs)])
        return np.array([np.interp(LAT, W["lat"][::-1], inl[::-1, c]) for c in range(MC)]).T

    def vec(la, lo):
        p_, l_ = np.radians(la), np.radians(lo)
        return np.stack([np.cos(p_) * np.cos(l_), np.cos(p_) * np.sin(l_), np.sin(p_)], -1)
    GR, GC = np.meshgrid(np.arange(MR), np.arange(MC), indexing="ij")
    allv = vec(LAT[GR.ravel()], lon[GC.ravel()])
    orr, occ = np.nonzero(ocean)
    ch, ci = cKDTree(vec(LAT[orr], lon[occ])).query(allv, k=1)
    D_COAST = (2 * R_M * np.arcsin(np.clip(ch / 2, 0, 1)) / 1000.0).reshape(MR, MC)
    NEAR = (orr[ci].reshape(MR, MC), occ[ci].reshape(MR, MC))
    if lake.any():
        lr, lc = np.nonzero(lake)
        chl, _ = cKDTree(vec(LAT[lr], lon[lc])).query(allv, k=1)
        d_lake = (2 * R_M * np.arcsin(np.clip(chl / 2, 0, 1)) / 1000.0).reshape(MR, MC)
        f_lk = np.where(land, LAKE_AMP * np.exp(-d_lake / L_LAKE_KM), 0.0)
    else:
        f_lk = np.zeros((MR, MC))
    MON_REACH = np.where(land, np.exp(-D_COAST / L_MON_KM), 0.0)
    coast_land = land & ndimage.binary_dilation(ocean, np.ones((3, 3)))
    z2g = lambda prof: np.interp(LAT, le, prof)
    # v2: slopes from elevation smoothed at SLOPE_SMOOTH_KM (latitude-scaled Gaussian)
    es = np.empty_like(elev)
    for i in range(MR):
        sx = min(SLOPE_SMOOTH_KM * 1000.0 / dx[i], MC / 4)
        es[i] = ndimage.gaussian_filter1d(elev[i], sx, mode="wrap")
    es = ndimage.gaussian_filter1d(es, SLOPE_SMOOTH_KM * 1000.0 / dy, axis=0, mode="nearest")
    es = np.where(land, es, 0.0)
    dhx = (np.roll(es, -1, 1) - np.roll(es, 1, 1)) / (2 * dx[:, None])
    dhy = np.zeros_like(es); dhy[1:-1] = -(es[2:] - es[:-2]) / (2 * dy)
    print(f"  v2: orographic slopes from elevation smoothed at {SLOPE_SMOOTH_KM:.0f} km")
    idx = np.arange(MR * MC).reshape(MR, MC)
    CK = RF / f"_ckpt_l6_recycling_diag_20260924_v1_{a.tag}"
    CK.mkdir(exist_ok=True)

    P_ph = np.zeros((N_PHASE, MR, MC), np.float32)
    M_ph = np.zeros((N_PHASE, MR, MC), np.float32)
    MON_ph = np.zeros((N_PHASE, MR, MC), np.float32)
    M_REF, resids, RHO_ph = None, [], []
    for k in range(N_PHASE):
        u, v = regrid(W["u_phases"][k]), regrid(W["v_phases"][k])
        w_up = np.where(land, u * dhx + v * dhy, 0.0)
        if beta_ph is None:
            lam = np.where(land, 1.0 - RECYCLE, 1.0) / TAU_RAIN_S + np.maximum(w_up, 0.0) / H_Q_M
            E = esat(np.clip(T_ph[k], -2.0, 40.0)) * (ocean.astype(float) + f_lake)
        else:                                               # lever B: explicit land evaporation, no recycling discount
            lam = 1.0 / TAU_RAIN_S + np.maximum(w_up, 0.0) / H_Q_M
            E = esat(np.clip(T_ph[k], -2.0, 40.0)) * (ocean.astype(float) + f_lake + beta_ph[k] * (1.0 - f_lake) * land)
        E_tot = E
        E = esat(np.clip(T_ph[k], -2.0, 40.0)) * (beta_ph[k] * (1.0 - f_lake) * land)   # land sources ONLY
        b = (E / TAU_RAIN_S).ravel()
        mk = CK / f"M_{k:02d}.npy"
        rows, cols, vals = [], [], []
        for i in range(MR):
            for j in range(MC):
                kk = idx[i, j]; diag = lam[i, j]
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
        if not mk.exists():
            sparse.save_npz(CK / f"A_{k:02d}.npz", Aop); np.save(CK / f"b_{k:02d}.npy", b)
            for attempt in (1, 2):
                rc = subprocess.run([sys.executable, "-c", SOLVE_ONE, str(CK), f"{k:02d}"]).returncode
                if rc == 0 and mk.exists():
                    break
                print(f"    phase {k}: subprocess exit {rc} (attempt {attempt})")
            else:
                raise SystemExit(f"phase {k}: factorisation failed twice")
            (CK / f"A_{k:02d}.npz").unlink(); (CK / f"b_{k:02d}.npy").unlink()
        Mx = np.load(mk)
        res = float(np.abs(Aop @ Mx - b).max() / np.abs(b).max()); resids.append(res)
        Mt = CHK["moisture_phases"][k].astype(float)
        # guard: the checked run's moisture must satisfy this operator with the full sources
        res_t = float(np.abs(Aop @ Mt.ravel() - (E_tot / TAU_RAIN_S).ravel()).max() / np.abs(E_tot / TAU_RAIN_S).max())
        assert res_t < 5e-3, f"phase {k}: operator does not reproduce the checked run (residual {res_t:.2e})"
        rho = np.clip(Mx.reshape(MR, MC) / np.maximum(Mt, 1e-30), 0.0, 1.0)
        RHO_ph.append(rho)
        Pk = CHK["P_rate_phases"][k].astype(float)
        wl_ = land & (f_lake < 0.5)
        print(f"  phase {k:2d}: land recycling (P-weighted) {float((rho * Pk * AR)[wl_].sum() / (Pk * AR)[wl_].sum()):.3f}"
              f" | residual {res:.1e} | checked-run residual {res_t:.1e}", flush=True)
        continue
        Mf = Mx.reshape(MR, MC)
        if M_REF is None:
            M_REF = float(np.mean(Mf[coast_land]))
        shift = ITCZ_AMP * math.sin(float(lams_circ[k]))
        pb = p_base(LAT, shift, a.storm_frac * shift)[:, None]
        f_moist = np.clip(Mf / M_REF, M_FLOOR, M_CEIL)
        upl = (u * dhx + v * dhy) * (RHO_A_CE / RHO_A_EARTH)
        f_oro = np.where(land, 1.0 + ORO_AMP * np.clip(upl, -ORO_CAP, ORO_CAP) / ORO_CAP, 1.0)
        T_loc_land = z2g(rl[:, k])[:, None] - lapse
        T_loc_oc = SST + z2g(ro[:, k] - ro.mean(1))[:, None]
        T_loc = np.where(ocean, T_loc_oc, T_loc_land)
        # v8: surrounding-ocean reference (normalized convolution, 500 km, latitude-scaled)
        num = np.where(ocean, T_loc_oc, 0.0); den = ocean.astype(float)
        ns, ds = np.empty_like(num), np.empty_like(den)
        for i_ in range(MR):
            sx_ = min(REF_KM * 1000.0 / dx[i_], MC / 4)
            ns[i_] = ndimage.gaussian_filter1d(num[i_], sx_, mode='wrap')
            ds[i_] = ndimage.gaussian_filter1d(den[i_], sx_, mode='wrap')
        ns = ndimage.gaussian_filter1d(ns, REF_KM * 1000.0 / dy, axis=0, mode='nearest')
        ds = ndimage.gaussian_filter1d(ds, REF_KM * 1000.0 / dy, axis=0, mode='nearest')
        T_ref = np.where(ds > 1e-3, ns / np.maximum(ds, 1e-12), T_loc[NEAR])
        dT = np.where(land, T_loc - T_ref, 0.0)
        gate = np.clip((dT - DT0_MON) / DTS_MON, -1.0, 1.0)
        amp = np.where(gate >= 0, A_MON_WET, A_MON_DRY)
        f_mon = np.maximum(np.where(land, 1.0 + amp * gate * MON_REACH * np.minimum(Mf / M_REF, 1.2), 1.0),
                           MON_FLOOR)
        f_itcz = 1.0 + 1.5 * np.exp(-((LAT[:, None] - shift) ** 2) / (2 * 6.0 ** 2))
        hn, hs = HADLEY_DESC + 0.3 * shift, -HADLEY_DESC + 0.3 * shift
        f_sub = np.clip(1.0 - 0.5 * (np.exp(-((LAT[:, None] - hn) ** 2) / (2 * 7.0 ** 2))
                                     + np.exp(-((LAT[:, None] - hs) ** 2) / (2 * 7.0 ** 2))), 0.1, 1.0)
        P = pb * f_moist * f_oro * f_itcz * f_sub * f_mon * (1.0 + f_lk)
        P_ph[k], M_ph[k], MON_ph[k] = P, Mf, f_mon
        print(f"  phase {k:2d} Ls {math.degrees(float(lams[k])):5.1f} ITCZ {shift:+5.1f} | "
              f"dT_ls p90 {np.percentile(dT[land], 90):+5.1f} | f_mon p10 {np.percentile(f_mon[land], 10):.2f} "
              f"p90 {np.percentile(f_mon[land], 90):.2f} | P land {np.average(P[land], weights=AR[land]):6.0f} "
              f"| residual {res:.1e}", flush=True)

    RHO = np.array(RHO_ph, np.float32)
    Pp = CHK["P_rate_phases"].astype(float)
    wl_ = land & (f_lake < 0.5)
    tot = float((RHO * Pp * AR[None])[:, wl_].sum() / (Pp * AR[None])[:, wl_].sum())
    bands = {}
    for lo_, hi_ in ((0, 10), (10, 25), (25, 40), (40, 55), (55, 70), (70, 90)):
        mb = wl_ & (np.abs(LAT)[:, None] >= lo_) & (np.abs(LAT)[:, None] < hi_)
        bands[f"{lo_}-{hi_}"] = round(float((RHO * Pp * AR[None])[:, mb].sum() / max((Pp * AR[None])[:, mb].sum(), 1e-30)), 3)
    print(f"  LAND RECYCLING RATIO (share of land P from land evaporation): {tot:.3f}  (Earth ~0.40; v9 implicit 0.40)")
    for kb, vb in bands.items():
        print(f"    |lat| {kb:6s} {vb:.3f}")
    np.savez_compressed(GEN / "recycling_v1.npz", rho_phases=RHO, rho_annual_Pw=(RHO * Pp).sum(0) / np.maximum(Pp.sum(0), 1e-30))
    (GEN / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, checked=a.check, land_et=a.land_et,
        land_recycling_ratio=round(tot, 4), by_abs_lat=bands, earth_reference="~0.40 (van der Ent et al. 2010)",
        residual_max=max(resids), date=str(date.today())), indent=1), encoding="utf-8")
    print(f"wrote {GEN.relative_to(PROJECT)}")
    return
    rate = P_ph.mean(0)                                    # mm per 360 Earth days (Koppen basis)
    Lm = land & (f_lake < 0.5)
    g_all = float(np.average(rate, weights=AR))
    g_land = float(np.average(rate[Lm], weights=AR[Lm]))
    g_oc = float(np.average(rate[ocean], weights=AR[ocean]))
    per_ce_year = rate * YEAR_ED / KOPPEN_YEAR_ED
    land_ce = g_land * YEAR_ED / KOPPEN_YEAR_ED
    alpha_legacy = LEGACY_CANON_PANN / land_ce
    print("\n  UNITS TEST (P_base read as an Earth-analog RATE):")
    print(f"    global area-mean {g_all:6.0f} mm / 360 Ed   (Earth ~{EARTH_GLOBAL_RATE:.0f})  "
          f"ratio {g_all/EARTH_GLOBAL_RATE:.2f}")
    print(f"    land {g_land:6.0f}  (Earth land ~{800*360/365.25:.0f})   ocean {g_oc:6.0f}  (Earth ocean ~{1100*360/365.25:.0f})")
    print(f"    the legacy reading (P_base per Cearoi year, x alpha, x 360/620) would give land "
          f"{g_land*alpha_legacy*KOPPEN_YEAR_ED/YEAR_ED:.0f} mm / 360 Ed")
    print(f"  F07: NO RESCALE. Land total per CEAROI year {land_ce:.0f} mm (old canon {LEGACY_CANON_PANN}); "
          f"the removed calibration would have applied alpha = {alpha_legacy:.4f}")

    def wq(f, m, qs):
        vv, aa = f[m], AR[m]; o = np.argsort(vv); vv, aa = vv[o], aa[o]
        c = np.cumsum(aa) / aa.sum()
        return [float(np.interp(q / 100, c, vv)) for q in qs]
    wf = lambda cond, m: float(AR[m & cond].sum() / AR[m].sum())
    q = wq(rate, Lm, [10, 50, 90])
    print(f"\n  land (area-weighted, mm / 360 Ed): p10 {q[0]:.0f}  p50 {q[1]:.0f}  p90 {q[2]:.0f}; "
          f"below 250: {100*wf(rate < 250, Lm):.1f}%   above 2000: {100*wf(rate > 2000, Lm):.1f}%")
    bands = {}
    for lo_, hi_ in ((0, 10), (10, 25), (25, 40), (40, 55), (55, 70), (70, 90)):
        m = Lm & (np.abs(LAT) >= lo_)[:, None] & (np.abs(LAT) < hi_)[:, None]
        if m.sum() > 50:
            bands[f"{lo_}-{hi_}"] = dict(land_pct=100 * float(AR[m].sum() / AR[Lm].sum()),
                                         p50=wq(rate, m, [50])[0], below250=100 * wf(rate < 250, m))
    EARTH = {"0-10": 1800, "10-25": 700, "25-40": 500, "40-55": 650, "55-70": 450, "70-90": 200}
    for k_, v_ in bands.items():
        print(f"    {k_:6s} land {v_['land_pct']:5.1f}%  p50 {v_['p50']:6.0f}  (Earth ~{EARTH[k_]})  <250 {v_['below250']:5.1f}%")

    # windward / leeward (the v12 symmetry test), on the annual-mean wind
    ua = np.mean([regrid(W["u_phases"][k]) for k in range(N_PHASE)], 0)
    va = np.mean([regrid(W["v_phases"][k]) for k in range(N_PHASE)], 0)
    sm = ndimage.uniform_filter(land.astype(float), size=9)
    gy, gx = np.gradient(sm); ox, oy = -gx, gy
    nn = np.hypot(ox, oy) + 1e-9; ox, oy = ox / nn, oy / nn
    onsh = -(ua * ox + va * oy) / (np.hypot(ua, va) + 1e-9)
    band = coast_land & (np.abs(LAT) >= 35)[:, None] & (np.abs(LAT) <= 65)[:, None]
    wet, dry = band & (onsh >= 0.5), band & (onsh <= -0.5)
    wlr = float(rate[wet].mean() / max(rate[dry].mean(), 1e-9))
    print(f"  windward/leeward mid-latitude coast: {rate[wet].mean():.0f} / {rate[dry].mean():.0f} mm = "
          f"{wlr:.2f}x (Earth ~4x; legacy v24 1.28x)")

    np.savez_compressed(GEN / "l6_precip_v1.npz",  # same schema as v1
                        P_rate_phases=P_ph, P_rate_annual=rate.astype(np.float32),
                        P_cearoi_year=per_ce_year.astype(np.float32),
                        moisture_phases=M_ph, monsoon_phases=MON_ph,
                        f_lake=f_lake.astype(np.float32), land=land, lat=LAT,
                        solar_longitudes_rad=lams,
                        basis=np.array("P_rate_*: mm per 360 Earth days (Koppen basis, an "
                                       "Earth-analog RATE); P_cearoi_year = rate x 620/360; "
                                       "phase k covers [k, k+1) x 38.75 Ed from perihelion"))
    (GEN / "report.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, lake_field=a.lake_field, land_et=a.land_et, change_from_v7="monsoon ocean reference smoothed 500 km (spoke defect)", storm_frac=a.storm_frac, tag=a.tag, date=str(date.today()),
        authority="S10 step 9; author 'begin'", baseline="R69",
        F07="REMOVED - no rescale; alpha the legacy would apply reported",
        alpha_legacy_would_apply=alpha_legacy,
        units_test=dict(global_rate=g_all, earth_global=EARTH_GLOBAL_RATE, land_rate=g_land,
                        ocean_rate=g_oc, land_per_cearoi_year=land_ce),
        land_quantiles_p10_p50_p90=q, below250_frac=wf(rate < 250, Lm),
        above2000_frac=wf(rate > 2000, Lm), bands=bands, windward_leeward=wlr,
        max_rel_residual=max(resids),
        constants=dict(tau_rain_d=9.1, recycle=RECYCLE, H_q_m=H_Q_M, itcz_amp=ITCZ_AMP,
                       hadley=HADLEY_DESC, monsoon=[A_MON_WET, A_MON_DRY, MON_FLOOR, DT0_MON,
                                                    DTS_MON, L_MON_KM], lake=[LAKE_AMP, L_LAKE_KM]),
        habitability_bias="P_base mid-latitude peak 1500 mm/yr vs Earth ~1000 (legacy v12, kept, logged)",
        input_graph=CL.provenance(FZ)), indent=1, default=float), encoding="utf-8")
    for f in CK.glob("M_*.npy"):
        f.unlink()
    CK.rmdir()
    print(f"\nwrote {GEN.name}/  (run.log inside)")


if __name__ == "__main__":
    main()
