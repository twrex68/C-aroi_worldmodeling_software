#!/usr/bin/env python3
"""
c1_l4_ocean_ebm_couple_v1.py  --  ADQ-40 lever 1 (physics): couple the overflow's
heat into the EBM, so the ice line and the ice-albedo feedback respond.

AUTHORITY
---------
Author, 2026-09-22, ADQ-40: *"Physics, then your levers."* Physics first; this
is the first physics lever, and the ONLY thing that changes against derivation
33. D_mid stays 0.80 (step 8 is the next lever), greenhouse stays 1.05.

METHOD -- ported from the legacy v17/v20 chain (S3a)
---------------------------------------------------
q_ocean_v20: a ZERO-SUM ocean heat-convergence field.
    SINK   (+) in each walled sea: C = B_SEA (theta - T_local)+, the heat the
           solved sea circulation actually delivers (sea_temperature_v20).
    SOURCE (-) over 0-56 N ocean, weighted 40% uniform + 60% by the poleward
           layer velocity smoothed over 800 km (the legacy's correction for a
           handful of western-boundary cells taking 539 W/m2).
    Whole field smoothed 350 km on a latitude-scaled kernel (the sea-wall
    cliff), then re-zeroed. Nothing is created; heat is only moved.
ebm_v17/v20: its ZONAL MEAN enters the EBM right-hand side,
        S(1-alpha) - (A + B T) + D d/dx[(1-x^2) dT/dx] + Q_zonal = 0,
    with albedo a function of T, so the ice line moves. A is re-bisected so the
    global mean stays at the locked 1.05 target (T1 is held, not re-tuned).
sst_overturning_v17: the zonal ANOMALY of the overflow is applied to SST; its
    zonal mean is no longer added separately -- it now passes through the EBM.
    This retires derivation 33's (i)/(ii) ambiguity: there is one answer.

THE OUTER LOOP is the one VERSION_LOG v21/v22 found non-convergent. Its root
cause (basin-mean brine) is fixed in c1_l4_overflow_v2; convergence is
measured here, not assumed, and the per-pass history is reported.

HELD FROM THE CORE, declared: the layer velocities u, v and thickness h of
thermal core v2. g'(phi) depends on T_env, so a changed T_env would move h
slightly; that is second order and is left for the step-8 matched run.

v3 (R70-9, D-UPW, author: "Build it now") = v2 + COASTAL EKMAN UPWELLING (--upwelling):
  offshore Ekman transport M = (tau x z)/(rho f) from the ANNUAL stress (winds v4),
  projected on the offshore coast normal; where it is offshore it lifts water from
  Z_UP = 100 m (a typical Earth source depth) over a coastal band of width L_R = 50 km:
      w = M_off * exp(-d/L_R) / L_R,   mu = w / H_mix
      u.grad(theta) + lambda theta + mu (theta - T_sub) = lambda T_env
      T_sub = T_abyss + (T_env - T_abyss) exp(-Z_UP / h)     (h: core v2 thermocline)
  An extra positive diagonal and a bounded source: the operator stays an M-matrix, so the
  SST stays between T_sub and T_env. |lat| < 5 deg excluded (f -> 0; equatorial
  upwelling is a different mechanism). Earth benchmark reported, not fitted: eastern-
  boundary coastal SST anomalies of -4 to -6 K (California, Benguela, Humboldt).
  With --upwelling off, v3 is v2 exactly.

v2 (R66-6, D08) = v1 + --core / --freeze / --purpose, so each experiment
arm couples its OWN core and psi. Defaults reproduce v1.

Run:  python c1_l4_ocean_ebm_couple_v2.py --b-sea 15 --tag X --core <npz> --freeze <json>
"""

import argparse
import json
import math
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu

import cearoi_metric_v1 as M
import cearoi_climate_loader_v1 as CL
import c1_greenhouse_tunes_v1 as EBM
import c1_ocean_north_read_v1 as NR
import c1_l4_overflow_v2 as OV

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
CORE = RF / "l4_thermal_core_20260922_v2/thermal_core_v1.npz"

T_FREEZE = OV.T_FREEZE
B_EFF = 3.1                               # the core's advective damping (unchanged)
LAMBDA = B_EFF / OV.C_SLAB
G_TUNE, D_MID_TUNE = 1.05, 0.80           # R55, unchanged
SRC_LAT = (0.0, 56.0)
SRC_FLOOR, SRC_SMOOTH_KM, Q_SMOOTH_KM = 0.4, 800.0, 350.0
MAX_OUTER, TOL_PW, TOL_T, RELAX = 30, 0.002, 0.01, 0.5


def smooth_sphere(F, sigma_km, G):
    """Latitude-scaled Gaussian: the same ground footprint at every latitude."""
    out = np.empty_like(F, dtype=np.float64)
    for i in range(F.shape[0]):
        s = sigma_km * 1000.0 / G.dx[i]
        out[i] = ndimage.gaussian_filter1d(F[i].astype(np.float64), min(s, F.shape[1] / 4),
                                           mode="wrap") if s > 0.05 else F[i]
    return ndimage.gaussian_filter1d(out, sigma_km * 1000.0 / G.dy, axis=0, mode="nearest")


def ebm_solve_Q(S, A, Qx, iters=400):
    Minv, q = EBM._operator(EBM.OBL, True, None)
    T = np.full(EBM.NX, 10.0)
    for _ in range(iters):
        Tn = Minv @ (S * q * (1 - EBM.albedo(T)) / 4.0 - A + Qx)
        if np.max(np.abs(Tn - T)) < 1e-10:
            return Tn
        T = 0.5 * T + 0.5 * Tn
    return T


def ebm_bisect_Q(S, target, Qx):
    lo, hi = 100.0, 300.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if ebm_solve_Q(S, mid, Qx).mean() > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


class Core:
    """The thermal-core v2 advect-relax operator, assembled ONCE and factorized;
    T_env only changes the right-hand side."""

    def __init__(self, usable, u, v, G, mu=None):
        MR, MC = usable.shape
        self.usable = usable
        self.mu = np.zeros((MR, MC)) if mu is None else mu
        idx = -np.ones((MR, MC), np.int64); n = int(usable.sum()); idx[usable] = np.arange(n)
        rows, cols, vals = [], [], []
        for i, j in zip(*np.where(usable)):
            k = idx[i, j]; diag = LAMBDA + self.mu[i, j]
            uu, vv = u[i, j], v[i, j]
            if uu != 0:
                ju = (j - 1) % MC if uu > 0 else (j + 1) % MC
                c = abs(uu) / G.dx[i]; diag += c; ku = idx[i, ju]
                if ku >= 0: rows.append(k); cols.append(ku); vals.append(-c)
                else: diag -= c
            if vv != 0:
                iu = i + 1 if vv > 0 else i - 1
                c = abs(vv) / G.dy; diag += c
                ku = idx[iu, j] if 0 <= iu < MR else -1
                if ku >= 0: rows.append(k); cols.append(ku); vals.append(-c)
                else: diag -= c
            rows.append(k); cols.append(k); vals.append(diag)
        self.A = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n))
        self.lu = splu(self.A)

    def sst(self, T_env, T_sub=None):
        b = LAMBDA * T_env[self.usable]
        if T_sub is not None:
            b = b + (self.mu * T_sub)[self.usable]
        x = self.lu.solve(b)
        resid = float(np.abs(self.A @ x - b).max() / max(np.abs(b).max(), 1e-30))
        Tp = np.zeros_like(T_env); Tp[self.usable] = x - T_env[self.usable]
        for i in range(T_env.shape[0]):
            m = self.usable[i]
            if m.any():
                Tp[i, m] -= Tp[i, m].mean()
        return np.maximum(T_env + Tp, T_FREEZE), Tp, resid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b-sea", type=float, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--d-mid", type=float, default=D_MID_TUNE)
    ap.add_argument("--core", default=str(CORE))
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--upwelling", action="store_true", help="R70-9: coastal Ekman upwelling")
    ap.add_argument("--s0-scale", type=float, default=1.0,
                    help="R69: star brightening factor on S0 (luminosity scale)")
    ap.add_argument("--greenhouse", type=float, default=G_TUNE,
                    help="R69: greenhouse multiple in the R55 construction")
    ap.add_argument("--n-mouths", type=float, default=OV.N_MOUTHS,
                    help="LEVER PREVIEW ONLY (ADQ-40): overflow channels per sea")
    a = ap.parse_args()
    B_SEA, D_MID = a.b_sea, a.d_mid
    OV.N_MOUTHS = a.n_mouths
    FZ = Path(a.freeze) if a.freeze else None
    CORE_P = Path(a.core)
    GEN = RF / f"l4_ocean_ebm_couple_20260922_v3_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")

    core = np.load(CORE_P)
    SST_v2, T_env_v2 = core["SST"].astype(float), core["T_env"].astype(float)
    u, v, LAT = core["u"].astype(float), core["v"].astype(float), core["lat"]
    oc, oc_meta = CL.load("ocean_psi", purpose=a.purpose, freeze_path=FZ,
                          expect_keys=["land", "H_m"])
    land = oc["land"]; ocean = ~land; H_m = oc["H_m"].astype(float)
    MR, MC = SST_v2.shape
    G = OV.Grid(LAT, MC)
    LON = (np.arange(MC) + 0.5) * 360.0 / MC
    LA = np.repeat(LAT[:, None], MC, 1)
    usable = ocean & (np.abs(np.cos(np.radians(LAT))) > 5e-3)[:, None]
    AR = G.AR
    print("=" * 78)
    print(f"ADQ-40 LEVER 1 -- overflow heat coupled into the EBM   B_SEA = {B_SEA}   D_mid = {D_MID}   mouths/sea = {OV.N_MOUTHS}")
    print("=" * 78)

    # ---- EBM baseline (R55) and the regression against core v2 --------------
    EBM.D_MID = D_MID; EBM._CACHE.clear()
    # R69: the R55 construction, target = T_airless(S0) + g * 33.4 K, with the
    # airless temperature RECOMPUTED for a brightened star (delta on the spec's
    # -21.3 C at the reference S0), then A bisected to the target as before.
    SIG = 5.670374419e-8
    S0_ref = EBM.S0_CEAROI
    airless = lambda S: (S * (1 - 0.30) / (4 * SIG)) ** 0.25 - 273.15
    EBM.S0_CEAROI = S0_ref * a.s0_scale
    d_air = airless(EBM.S0_CEAROI) - airless(S0_ref)
    G_USE = a.greenhouse
    target = EBM.T_AIRLESS_C + d_air + G_USE * EBM.EARTH_GH_K
    STAR_CHANGED = (a.s0_scale != 1.0 or G_USE != G_TUNE)
    print(f"  R69 star x{a.s0_scale} (S0 {EBM.S0_CEAROI:.2f}), airless {EBM.T_AIRLESS_C + d_air:+.3f} C, "
          f"greenhouse {G_USE} -> target mean {target:.3f} C")
    A0 = EBM.bisect_A(EBM.S0_CEAROI, target)
    T0, _ = EBM.solve(EBM.S0_CEAROI, A0, EBM.OBL)
    Tz0 = ebm_solve_Q(EBM.S0_CEAROI, A0, np.zeros(EBM.NX))
    print(f"  EBM baseline: mean {T0.mean():.3f} C, A {A0:.3f}; Q=0 path agrees to "
          f"{np.abs(Tz0 - T0).max():.1e} C")
    Tenv0 = np.repeat(np.maximum(np.interp(LAT, EBM._lat, T0), T_FREEZE)[:, None], MC, 1)
    print(f"  T_env regression vs core v2: max |diff| {np.abs(Tenv0 - T_env_v2)[ocean].max():.1e} C")

    # ---- R70-9: coastal Ekman upwelling -------------------------------------
    mu_up = np.zeros((MR, MC)); up_rep = dict(enabled=bool(a.upwelling))
    h_core = core["h"].astype(float)
    Z_UP, L_R_KM = 100.0, 50.0
    def T_sub_of(T_env):
        T_abyss = float(T_env[ocean].min())
        return T_abyss + (T_env - T_abyss) * np.exp(-Z_UP / np.maximum(h_core, 50.0))
    if a.upwelling:
        Wd, wdm = CL.load("winds", purpose=a.purpose, freeze_path=FZ, expect_keys=["taux", "tauy", "lat"])
        lat_w = Wd["lat"]; lon_s = np.arange(MC) * 360.0 / MC
        def rg(f2):
            Hs, Ws = f2.shape; src = np.arange(Ws) * 360.0 / Ws
            inl = np.array([np.interp(lon_s, src, f2[r], period=360.0) for r in range(Hs)])
            return np.array([np.interp(LAT, lat_w[::-1], inl[::-1, c]) for c in range(MC)]).T
        tx, ty = rg(Wd["taux"].astype(float)), rg(Wd["tauy"].astype(float))
        f_c = 2 * (2 * np.pi / (27.947 * 3600)) * np.sin(np.radians(LAT))[:, None]
        okf = (np.abs(LAT) >= 5.0)[:, None]
        f_s = np.where(okf, f_c, 1.0)
        Mx, My = ty / (OV.RHO_W * f_s), -tx / (OV.RHO_W * f_s)          # Ekman transport, m2/s
        from scipy import ndimage as _nd
        Lf = _nd.gaussian_filter(land.astype(float), 1.5, mode=("nearest", "wrap"))
        gyL = np.zeros_like(Lf); gyL[1:-1] = (Lf[:-2] - Lf[2:]) / (2 * G.dy)       # north +
        gxL = (np.roll(Lf, -1, 1) - np.roll(Lf, 1, 1)) / (2 * G.dx[:, None])
        nrm = np.hypot(gxL, gyL) + 1e-30
        nx, ny = -gxL / nrm, -gyL / nrm                                             # offshore
        d_km = _nd.distance_transform_edt(~land) * (G.dy / 1000.0)
        band = usable & (d_km <= 3 * L_R_KM) & okf & (nrm > 1e-9)
        M_off = np.where(band, Mx * nx + My * ny, 0.0)
        w_up = np.where(band & (M_off > 0), M_off * np.exp(-d_km / L_R_KM) / (L_R_KM * 1000.0), 0.0)
        mu_up = w_up / OV.H_MIX
        upc = w_up > 0
        up_rep.update(winds=wdm["version"], z_up_m=Z_UP, L_R_km=L_R_KM,
                      band_cells=int(band.sum()), upwelling_cells=int(upc.sum()),
                      w_m_per_day_p50=float(np.median(w_up[upc]) * 86400) if upc.any() else 0.0,
                      w_m_per_day_p95=float(np.percentile(w_up[upc], 95) * 86400) if upc.any() else 0.0,
                      mu_over_lambda_p50=float(np.median(mu_up[upc]) / LAMBDA) if upc.any() else 0.0)
        print(f"  R70-9 UPWELLING: {upc.sum():,} coastal cells upwelling; w p50 "
              f"{up_rep['w_m_per_day_p50']:.2f} p95 {up_rep['w_m_per_day_p95']:.2f} m/day "
              f"(Earth coastal ~1-10); mu/lambda p50 {up_rep['mu_over_lambda_p50']:.1f}")
    C = Core(usable, u, v, G, mu=mu_up)
    SST0, _, r0 = C.sst(Tenv0, T_sub_of(Tenv0) if a.upwelling else None)
    reg = float(np.abs(SST0 - SST_v2)[usable].max())
    print(f"  core SST regression vs core v2: max |diff| {reg:.1e} C (residual {r0:.1e})")
    if D_MID == D_MID_TUNE and CORE_P == CORE and not STAR_CHANGED and reg > 1e-3:
        raise SystemExit("core regression failed -- the refactored operator is not core v2")
    if D_MID != D_MID_TUNE or STAR_CHANGED:
        print(f"  (D_mid {D_MID} != core v2's {D_MID_TUNE}: the regression is not expected to hold;"
              f" u, v, h are HELD from core v2 -- declared)")

    # LP northern land weights (the R55 T5 metric)
    z = np.load(EBM.STITCH, allow_pickle=False)
    wl, _ = M.world_latlon(z["land"].shape)
    WL = np.repeat(wl[:, None], z["land"].shape[1], 1)
    wa = M.cell_area_km2(wl, 2 * M.WORLD_LAT_MAX / z["land"].shape[0], 360.0 / z["land"].shape[1])
    WA = np.repeat(np.atleast_1d(wa)[:, None], z["land"].shape[1], 1)
    lpn = z["land"] & (z["owner"] == EBM.LP_OWNER) & (WL >= 55.0)
    lp_lat, lp_w = WL[lpn], WA[lpn] / WA[lpn].sum()

    def ebm_metrics(T):
        return dict(mean=float(T.mean()), equator=EBM.at(T, 0), lat45=EBM.at(T, 45),
                    lat56=EBM.at(T, 56), lat60=EBM.at(T, 60), lat65=EBM.at(T, 65),
                    lat70=EBM.at(T, 70), drop_0_60=EBM.at(T, 0) - EBM.at(T, 60),
                    tropical=float(T[np.abs(EBM._lat) <= 24].mean()),
                    iso0=EBM.isotherm(T, 0.0), LP_north=float(np.interp(lp_lat, EBM._lat, T) @ lp_w),
                    albedo=float(EBM.albedo(T).mean()))

    # ---- overflow, as a function of (SST, T_env) ----------------------------
    A_oc, _ = OV.seasonal_amplitude(LAT)
    dS = OV.S_OCEAN * (OV.H_ICE / OV.H_MIX) * (1 - OV.S_ICE / OV.S_OCEAN)
    drho_hal = OV.RHO_W * OV.BETA_S * dS
    f_sill = 2 * OV.OMEGA * math.sin(math.radians(58.0))
    lam_sea = B_SEA / OV.C_SLAB
    annulus = ocean & (LA >= OV.RING_S) & (LA < OV.RING_N)
    amb = usable & (LA >= 45.0) & (LA < 52.0)
    geo = {}
    for name, (w, e) in OV.SECTORS.items():
        sea = annulus & OV.lonband(LON, w, e)[None, :]
        mouth = sea & (np.abs(LA - OV.RING_S) < 1.2) & \
            OV.lonband(LON, (w + OV.MOUTH_INSET) % 360, (e - OV.MOUTH_INSET) % 360)[None, :]
        geo[name] = dict(sea=sea, mouth=mouth, band=OV.lonband(LON, w, e)[None, :])

    def overflow(SSTb, T_env):
        SST = SSTb.copy()
        for _ in range(10):
            T_win = np.maximum(SST - A_oc[:, None], T_FREEZE)
            T_win_b = np.maximum(SSTb - A_oc[:, None], T_FREEZE)
            new, secs = SSTb.copy(), {}
            conv = np.zeros_like(SSTb)
            for name, gm in geo.items():
                sea, mouth = gm["sea"], gm["mouth"]
                area = float(AR[sea].sum())
                form = sea & (T_win <= T_FREEZE + 0.05)
                a_form = float(AR[form].sum())
                src = form if a_form > 0.02 * area else sea
                ab = amb & gm["band"]
                T_in = float(np.average(SSTb[ab], weights=AR[ab]))
                sig_amb = float(np.average(OV.sigma(T_win_b[ab]), weights=AR[ab]))
                sig_src = float(np.average(OV.sigma(T_win[src]), weights=AR[src]))
                gp = OV.G_CE * (max(sig_src - sig_amb, 0.05) + drho_hal) / OV.RHO_W
                h_pool = min(float(np.mean(np.clip(H_m[sea] - OV.SILL_M, 0, 800))), 400.0)
                Q_chan = OV.N_MOUTHS * gp * h_pool ** 2 / (2 * f_sill) * OV.ENTRAIN
                Q_form = a_form * OV.H_MIX / OV.YEAR_S
                Q = min(Q_chan, Q_form)
                T_out = float(np.average(T_win[src], weights=AR[src]))
                budget = OV.RHO_W * OV.CP_W * Q * max(T_in - T_out, 0.5)
                h_sea = max(min(Q * 3.0 * 3.156e7 / max(area, 1.0), OV.SILL_M), OV.H_MIX)
                uo, vo, lim = OV.overturning_limb(G, sea, mouth, Q, h_sea)
                mu = Q / max(float(AR[mouth].sum()) * h_sea, 1.0)
                th, mp = OV.sea_solve(G, sea, mouth, np.where(sea, u + uo, 0.0),
                                      np.where(sea, v + vo, 0.0), T_env, lam_sea, mu, T_in)
                th = np.maximum(th, T_FREEZE)
                c = np.where(sea, B_SEA * np.maximum(th - T_env, 0.0), 0.0)
                conv += c
                new = np.where(sea, th, new)
                secs[name] = dict(Q_Sv=Q / 1e6, limited_by="channel" if Q_chan <= Q_form else "formation",
                                  ice_forming_frac=a_form / area, T_in_C=T_in, g_prime=gp,
                                  budget_PW=budget / 1e15,
                                  delivered_PW=float((c * AR)[sea].sum()) / 1e15,
                                  max_principle=mp, limb_err=lim["operator_mass_err"])
            dT = float(np.nanmax(np.abs(new - SST)[annulus]))
            SST = new
            if dT < 0.02:
                break
        return SST, conv, secs

    def q_field(conv):
        sink_W = float((conv * AR).sum())
        srcm = usable & (LA >= SRC_LAT[0]) & (LA < SRC_LAT[1])
        pf = smooth_sphere(np.where(srcm, np.maximum(v, 0.0), 0.0), SRC_SMOOTH_KM, G)
        pf = pf / max(pf[srcm].mean(), 1e-30)
        blend = np.where(srcm, SRC_FLOOR + (1 - SRC_FLOOR) * pf, 0.0)
        Q = conv - blend / (blend * AR).sum() * sink_W
        Q = np.where(ocean, smooth_sphere(Q, Q_SMOOTH_KM, G), 0.0)
        Q -= (Q * AR).sum() / (ocean * AR).sum() * ocean
        return Q, sink_W, float((-Q[srcm]).mean())

    def zonal_to_ebm(Q):
        Qrow = (Q * AR).sum(1) / AR.sum(1)          # per unit area of the whole band
        Qx = np.interp(EBM._lat, LAT[::-1], Qrow[::-1])
        return Qx - Qx.mean(), float(Qx.mean())     # EBM grid is equal-area

    # ---- the outer loop -----------------------------------------------------
    T_env, SSTc, A_cur = Tenv0, SST0, A0
    Qx = np.zeros(EBM.NX)
    hist = []
    for p in range(1, MAX_OUTER + 1):
        SSTo, conv, secs = overflow(SSTc, T_env)
        Q, sink_W, src_mean = q_field(conv)
        Qx_new, qbias = zonal_to_ebm(Q)
        Qx = Qx_new if p == 1 else (1 - RELAX) * Qx + RELAX * Qx_new
        A_cur = ebm_bisect_Q(EBM.S0_CEAROI, target, Qx)
        T = ebm_solve_Q(EBM.S0_CEAROI, A_cur, Qx)
        T_env_new = np.repeat(np.maximum(np.interp(LAT, EBM._lat, T), T_FREEZE)[:, None], MC, 1)
        dTenv = float(np.abs(T_env_new - T_env)[ocean].max())
        T_env = T_env_new
        SSTc, _, rc = C.sst(T_env, T_sub_of(T_env) if a.upwelling else None)
        tQ = sum(s["Q_Sv"] for s in secs.values())
        hist.append(dict(pass_=p, Q_Sv=tQ, sink_PW=sink_W / 1e15, dT_env=dTenv,
                         A=A_cur, T60=EBM.at(T, 60), LP_north=float(np.interp(lp_lat, EBM._lat, T) @ lp_w),
                         source_mean_W_m2=src_mean, zonal_Q_bias=qbias))
        print(f"  pass {p:2d}: overflow {tQ:6.2f} Sv, sink {sink_W/1e15:.3f} PW, "
              f"source {src_mean:.2f} W/m2, EBM 60N {EBM.at(T,60):+.2f} C, "
              f"LP-north {hist[-1]['LP_north']:+.2f} C, max dT_env {dTenv:.3f} C")
        if p > 2 and dTenv < TOL_T and abs(hist[-1]["sink_PW"] - hist[-2]["sink_PW"]) < TOL_PW:
            print(f"  CONVERGED at pass {p}")
            break
    converged = p < MAX_OUTER or (dTenv < TOL_T)

    # final fields on the converged state
    SSTo, conv, secs = overflow(SSTc, T_env)
    added = np.where(annulus, SSTo - SSTc, 0.0)
    SST = SSTc.copy()
    for i in range(MR):
        m = usable[i]
        if m.any() and annulus[i].any():
            SST[i, m] = SSTc[i, m] + added[i, m] - added[i, m].mean()
    SST = np.where(ocean, np.maximum(SST, T_FREEZE), np.nan)
    T_win = np.where(ocean, np.maximum(SST - A_oc[:, None], T_FREEZE), np.nan)
    SST_base = np.where(ocean, SST0, np.nan)

    m0, m1 = ebm_metrics(T0), ebm_metrics(T)
    print("\n  EBM ZONAL PROFILE, before -> after coupling (air, C):")
    for k in ("mean", "equator", "tropical", "lat45", "lat56", "lat60", "lat65", "lat70",
              "drop_0_60", "iso0", "LP_north", "albedo"):
        print(f"    {k:10s} {m0[k]:+9.3f} -> {m1[k]:+9.3f}   ({m1[k]-m0[k]:+.3f})")
    print(f"    A          {A0:9.3f} -> {A_cur:9.3f}  (re-bisected: mean held at {target:.2f})")
    t2 = "PASS" if 21 <= m1["drop_0_60"] <= 25 else ("flat" if m1["drop_0_60"] < 21 else "steep")
    t5 = "PASS" if 0 <= m1["LP_north"] <= 8 else ("cold" if m1["LP_north"] < 0 else "warm")
    print(f"    T2 gradient {t2};  T5 LP north {t5} (zonal air, pre-lapse, pre-maritime)")

    own = NR.owner_on_solver_grid(MR, MC)
    rows = []
    print("\n  NORTHERN COASTS, annual SST (C):")
    print(f"    {'coast':20s}{'core v2':>9}{'coupled':>9}{'change':>8}{'winter':>8}")
    for nm, code, side in (("L/P west", 7, "west"), ("L/P east", 7, "east"),
                           ("Sironia", 9, None), ("Maris", 8, None), ("Kal Torith", 3, None)):
        body = (own == code) & land
        for lo, hi in ((55, 65), (65, 75)):
            near = ndimage.binary_dilation(body, np.ones((5, 5))) & usable & (LA >= lo) & (LA < hi)
            if side:
                keep = np.zeros_like(near)
                for i, j in zip(*np.where(near)):
                    e = any(body[i, (j + k) % MC] for k in (1, 2))
                    w = any(body[i, (j - k) % MC] for k in (1, 2))
                    if (side == "west" and e and not w) or (side == "east" and w and not e):
                        keep[i, j] = True
                near = keep
            if not near.any():
                continue
            r = dict(coast=f"{nm} {lo}-{hi}N", core=float(np.nanmean(SST_base[near])),
                     coupled=float(np.nanmean(SST[near])), winter=float(np.nanmean(T_win[near])))
            rows.append(r)
            print(f"    {r['coast']:20s}{r['core']:>+9.2f}{r['coupled']:>+9.2f}"
                  f"{r['coupled']-r['core']:>+8.2f}{r['winter']:>+8.2f}")
    ice0 = float((np.maximum(SST_base - A_oc[:, None], T_FREEZE)[annulus] <= T_FREEZE + 1e-6).mean())
    ice1 = float((T_win[annulus] <= T_FREEZE + 1e-6).mean())
    oc_ice0 = float((SST_base[usable] <= T_FREEZE + 1e-6).mean())
    oc_ice1 = float((SST[usable] <= T_FREEZE + 1e-6).mean())
    print(f"\n  annulus winter-freezing {100*ice0:.0f}% -> {100*ice1:.0f}%;  "
          f"annual ice-floor, world ocean {100*oc_ice0:.1f}% -> {100*oc_ice1:.1f}%")
    tQ = sum(s["Q_Sv"] for s in secs.values())
    print(f"  overflow {tQ:.1f} Sv, delivered {sum(s['delivered_PW'] for s in secs.values()):.2f} PW "
          f"(canon 32 Sv / 1.3 PW)")
    for k, s in secs.items():
        print(f"    {k:11s} Q {s['Q_Sv']:5.2f} Sv ({s['limited_by']}), T_in {s['T_in_C']:+.2f}, "
              f"ice-forming {100*s['ice_forming_frac']:.0f}%, delivered {s['delivered_PW']:.3f} PW, "
              f"maxP {'OK' if s['max_principle'] else 'VIOLATED'}")

    GEN.mkdir(parents=True)
    np.savez_compressed(GEN / "coupled_v1.npz", SST=np.nan_to_num(SST).astype(np.float32),
                        T_winter=np.nan_to_num(T_win).astype(np.float32),
                        T_env=T_env.astype(np.float32), Q_ocean=Q.astype(np.float32),
                        T_ebm=T.astype(np.float32), lat_ebm=EBM._lat, Q_zonal_ebm=Qx, lat=LAT)
    (GEN / "report.json").write_text(json.dumps(dict(
        producer="c1_l4_ocean_ebm_couple_v3.py", core=str(CORE_P), upwelling=up_rep, date=str(date.today()),
        authority="ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66)",
        B_SEA=B_SEA, converged=bool(converged), history=hist,
        ebm_before=m0, ebm_after=m1, A_before=A0, A_after=A_cur, T2=t2, T5=t5,
        coasts=rows, seas=secs, annulus_winter_ice=[ice0, ice1],
        ocean_annual_ice=[oc_ice0, oc_ice1], core_regression=reg,
        held=dict(u_v_h="thermal core v2"), greenhouse=G_USE, s0_scale=a.s0_scale, target_mean=target, D_mid=D_MID, n_mouths=OV.N_MOUTHS,
        lever_preview=bool(OV.N_MOUTHS != 1.0),
        input_graph=CL.provenance(FZ)), indent=1, default=float), encoding="utf-8")
    print(f"\nwrote {GEN.name}/")


if __name__ == "__main__":
    main()
