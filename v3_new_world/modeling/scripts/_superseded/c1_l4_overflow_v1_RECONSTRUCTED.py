# RECONSTRUCTED 2026-09-22 from the S10 session transcript (4b7668d9-...jsonl):
# the final Write of c1_l4_overflow_v1.py plus the one comment Edit applied before it ran.
# This is the source that produced rf1/l4_overflow_20260922_v1_bsea03 (SUPERSEDED: its
# overturning limb used only the host basin). The live file was patched and renamed to
# c1_l4_overflow_v2.py in place, which is why this copy had to be recovered.
#!/usr/bin/env python3
"""
c1_l4_overflow_v1.py  --  step 7b: the Northern Sea Walls overflow, rebuilt on
the three sectors the new map already forms.

AUTHORITY
---------
Author, 2026-09-22: *"Three sectors as the three seas."* R64-2 established
that bed v7's walls form canon's three seas at canon scale: sectors of
5.64 / 5.92 / 5.21 M sq mi, annulus 16.77 against canon's 16.5-18.0.

WHAT IS PORTED, AND FROM WHERE (S3a)
------------------------------------
sst_overturning_v20 -- the overflow budget, WITH the root-cause fix its v22
  comment carries but the chain never re-ran: DENSITY CONTRAST from the
  ice-forming region only (full brine strength), VOLUME from that region's
  area, one mixed layer per winter:
      Q = min( Q_chan, Q_form )
      Q_chan = g' h_pool^2 / (2 f_sill) * ENTRAIN     (Whitehead hydraulics)
      Q_form = A_form * H_mix / year                  (formation-limited)
  A warmer sea has less ice-forming area -> less overflow -> less heat: a
  NEGATIVE feedback. The loop is iterated and its convergence REPORTED.
sea_temperature_v20 -- the delivery, with BOTH of its documented lessons:
  * the inflow is the SURFACE LIMB OF AN OVERTURNING, divergent, so it is
    added as a finite-volume potential flow (enters at the mouth, sinks
    uniformly), host component only, gauge pinned on a mouth cell;
  * THE MOUTH IS A FLUX, NOT A TEMPERATURE. Its own log shows a Dirichlet
    mouth ratcheting (ice 0.669 -> 0.383 over 7 passes, Maris -0.9 -> -5.2 C).
    The mouth relaxes toward T_in at mu = Q / (A_mouth h), so the forcing falls
    as Q falls. Upwind -> M-matrix -> theta <= T_in is a theorem, not a clamp.

WHAT IS NEW, AND DECLARED
-------------------------
* WINTER CONDITIONS. The legacy read T_winter / sigma_winter from a seasonal
  EBM; the R55 core is annual. The winter SST is derived as the annual SST
  minus the damped seasonal half-amplitude of a mixed-layer slab driven by the
  first harmonic of absorbed insolation on the real orbit:
      A(phi) = F_s(phi) / sqrt( B_SEASONAL^2 + (omega C)^2 )
  The 620-Ed year lowers omega, so omega*C is ~36 W/m2/K against Earth's ~61:
  a larger seasonal swing than Earth's at the same latitude.
  B_SEASONAL = 15 W/m2/K, fixed in every run (not the lever).
* THE MOUTH. Bed v7's 56 N wall is a continuous submerged ridge (crest 610 m),
  not a gap, so the mouth is the sector's whole 56 N edge less 5 deg at each
  meridional ridge -- the legacy's inset.
* B_SEA IS RUN AT BOTH VALUES, as the legacy did ("both are run and
  reported"): 3.1 (far-field effective damping) and 15 (the low end of the
  Nordic-Seas winter range 15-30). It is F08's contested constant; it is the
  ONE lever in this file, and it is a bracket, not a tune.

THE DOUBLE-COUNT, stated rather than hidden
-------------------------------------------
R55's D_mid = 0.80 was set so the ATMOSPHERE ALONE just passes T2/T5, so it
already carries some of the transport the overflow represents. Reported both:
  (i)  ABSOLUTE -- the sea's own solved temperature (double-counts vs D 0.80).
  (ii) ZONAL ANOMALY -- the overflow's addition with its zonal mean removed
       (no double count; a lower bound).
R55-4 names the resolution: explicit ocean transport lets D_mid come down --
the step-8 matched experiment. This file does not change D.

Run:  python c1_l4_overflow_v1.py --b-sea 3.1 --tag bsea03
      python c1_l4_overflow_v1.py --b-sea 15  --tag bsea15
"""

import argparse
import json
import math
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve

import cearoi_metric_v1 as M
import cearoi_climate_loader_v1 as CL
import c1_ocean_north_read_v1 as NR

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
CORE = RF / "l4_thermal_core_20260922_v2/thermal_core_v1.npz"

R_M = M.RADIUS_KM * 1000.0
OMEGA = 2 * np.pi / (27.947 * 3600)
G_CE = 1.198 * 9.80665
RHO_W, CP_W = 1027.0, 3990.0
T_FREEZE = -1.9
H_MIX = 75.0
C_SLAB = RHO_W * CP_W * H_MIX
YEAR_S = 620.0 * 86400.0
OMEGA_YR = 2 * np.pi / YEAR_S
B_SEASONAL = 15.0
S_OCEAN, S_ICE, H_ICE, BETA_S = 35.0, 5.0, 0.25, 7.6e-4
ENTRAIN, N_MOUTHS = 2.5, 1.0
SILL_M = 427.0                   # legacy mouth depth; bed v7 seawall_mouth_m
CREST_M = 610.0                  # bed v7 seawall_crest_m (reported alternative)
V_CAP = 1.50
ALBEDO = 0.31
RING_S, RING_N = 56.0, 75.0
MOUTH_INSET = 5.0
SECTORS = {"A 160-272E": (160.0, 272.1), "B 272-360E": (272.1, 359.6),
           "C 0-160E": (359.6, 160.0)}
MAX_PASS, TOL_Q, TOL_T = 40, 0.005, 0.02


def lonband(LON, a, b):
    return ((LON >= a) & (LON < b)) if b > a else ((LON >= a) | (LON < b))


def alpha_sw(T):
    T = np.clip(T, -2.0, 32.0)
    return 5.2e-5 + 8.1e-6 * T - 5.4e-8 * T ** 2


def sigma(T):
    """Thermal density anomaly at S = 35, kg/m3, relative to 4 C (EOS form of
    the core's alpha(T)); the haline term enters separately as brine."""
    return -RHO_W * alpha_sw(T) * (T - 4.0)


def seasonal_amplitude(lat_deg):
    ecc, peri, tilt, S0 = 0.0167, 337.5, 24.0, 1361.0 * 2.215 / 1.5205 ** 2
    n = 1240
    t = np.linspace(0.0, 1.0, n, endpoint=False)
    Mn = 2 * np.pi * t
    E = Mn.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - Mn) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc ** 2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(math.sin(math.radians(tilt)) * np.sin(nu + math.radians(peri)))
    la = np.radians(lat_deg)[:, None]
    H = np.arccos(np.clip(-np.tan(la) * np.tan(dec), -1, 1))
    q = S0 * (H * np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.sin(H)) / np.pi / r ** 2
    F_s = (1 - ALBEDO) * np.abs(np.fft.rfft(q, axis=1)[:, 1]) * 2.0 / n
    return F_s / math.sqrt(B_SEASONAL ** 2 + (OMEGA_YR * C_SLAB) ** 2), F_s


class Grid:
    def __init__(self, LAT, MC):
        self.LAT, self.MR, self.MC = LAT, LAT.size, MC
        self.dphi = np.radians(180.0 / self.MR)
        self.dlam = np.radians(360.0 / MC)
        self.dy = R_M * self.dphi
        self.dx = R_M * np.maximum(np.abs(np.cos(np.radians(LAT))), 5e-3) * self.dlam
        ca = (R_M ** 2) * self.dlam * np.abs(
            np.sin(np.radians(LAT + 90.0 / self.MR)) - np.sin(np.radians(LAT - 90.0 / self.MR)))
        self.AR = np.repeat(ca[:, None], MC, 1)
        lat_face = 0.5 * (LAT[:-1] + LAT[1:])
        self.L_ns = R_M * np.maximum(np.cos(np.radians(lat_face)), 5e-3) * self.dlam
        self.L_ew = R_M * self.dphi


def overturning_limb(G, sea, mouth, Q, h):
    """Finite-volume potential flow: Q enters on the mouth, sinks uniformly over
    the host component (sea_temperature_v20.overturning_limb, ported)."""
    MR, MC = G.MR, G.MC
    lab3, _ = ndimage.label(np.concatenate([sea] * 3, axis=1))
    lab = lab3[:, MC:2 * MC]
    hs = np.unique(lab[mouth & (lab > 0)])
    uo, vo = np.zeros((MR, MC)), np.zeros((MR, MC))
    if hs.size == 0 or Q <= 0:
        return uo, vo, dict(connected_frac=0.0, mass_Sv=0.0, expect_Sv=0.0, capped=0.0)
    host = max(hs, key=lambda L: float(G.AR[(lab == L) & mouth].sum()))
    comp = lab == host
    A_c, A_m = float(G.AR[comp].sum()), float(G.AR[comp & mouth].sum())
    S = np.where(comp, -Q / A_c, 0.0) + np.where(comp & mouth, Q / A_m, 0.0)
    idx = -np.ones((MR, MC), np.int64); n = int(comp.sum()); idx[comp] = np.arange(n)
    rows, cols, vals = [], [], []; b = np.zeros(n)
    for k, (i, j) in enumerate(zip(*np.where(comp))):
        diag = 0.0
        faces = [(i, (j - 1) % MC, h * G.L_ew / G.dx[i]), (i, (j + 1) % MC, h * G.L_ew / G.dx[i])]
        if i + 1 < MR: faces.append((i + 1, j, h * G.L_ns[i] / G.dy))
        if i - 1 >= 0: faces.append((i - 1, j, h * G.L_ns[i - 1] / G.dy))
        for ni, nj, T in faces:
            if idx[ni, nj] >= 0:
                diag -= T; rows.append(k); cols.append(idx[ni, nj]); vals.append(T)
        b[k] = S[i, j] * G.AR[i, j] if diag != 0.0 else 0.0
        rows.append(k); cols.append(k); vals.append(diag if diag != 0.0 else 1.0)
    A = sparse.csr_matrix((vals, (rows, cols)), shape=(n, n)).tolil()
    gi, gj = np.where(comp & mouth)
    g = int(idx[gi[0], gj[0]])
    A[g, :] = 0.0; A[g, g] = 1.0; b[g] = 0.0
    chi = np.zeros((MR, MC)); chi[comp] = spsolve(sparse.csc_matrix(A), b)
    # div(h grad chi) = S with S > 0 at the mouth, so U = h grad(chi) runs
    # away from the mouth; the velocity is grad(chi). The mass check verifies.
    gx = (np.roll(chi, -1, 1) - np.roll(chi, 1, 1)) / (2 * G.dx[:, None])
    gy = np.zeros((MR, MC)); gy[1:-1] = -(chi[2:] - chi[:-2]) / (2 * G.dy)   # rows run south
    uo[comp], vo[comp] = gx[comp], gy[comp]
    spd = np.hypot(uo, vo); hot = spd > V_CAP
    f2 = np.where(hot, V_CAP / np.maximum(spd, 1e-12), 1.0); uo *= f2; vo *= f2
    # mass check by the same face fluxes that built the operator
    net = np.zeros((MR, MC))
    for sh in (-1, 1):
        nb = np.roll(chi, sh, 1); ok = np.roll(comp, sh, 1) & comp
        net += np.where(ok, h * G.L_ew / G.dx[:, None] * (nb - chi), 0.0)
        nb = np.roll(chi, sh, 0); ok = np.roll(comp, sh, 0) & comp
        net += np.where(ok, h * np.r_[G.L_ns, G.L_ns[-1]][:, None] / G.dy * (nb - chi), 0.0)
    sink = -float(net[comp & ~mouth].sum())
    return uo, vo, dict(connected_frac=round(A_c / float(G.AR[sea].sum()), 3),
                        mass_Sv=round(sink / 1e6, 3),
                        expect_Sv=round(Q * (1 - A_m / A_c) / 1e6, 3),
                        mean_cm_s=round(100 * float(np.hypot(uo, vo)[comp].mean()), 2),
                        capped=round(float(hot[comp].mean()), 4))


def sea_solve(G, sea, mouth, u, v, T_loc, lam, mu, T_in):
    """u.grad(theta) + lam theta + mu_mouth (theta - T_in) = lam T_loc, upwind,
    no-flux at walls (sea_temperature_v20, ported)."""
    MR, MC = G.MR, G.MC
    idx = -np.ones((MR, MC), np.int64); n = int(sea.sum()); idx[sea] = np.arange(n)
    rows, cols, vals = [], [], []; b = np.zeros(n)
    for k, (i, j) in enumerate(zip(*np.where(sea))):
        diag, rhs = lam, lam * T_loc[i, j]
        if mouth[i, j]:
            diag += mu; rhs += mu * T_in
        for comp, a_idx, b_idx, step in ((u[i, j], (i, (j - 1) % MC), (i, (j + 1) % MC), G.dx[i]),
                                         (v[i, j], (min(i + 1, MR - 1), j), (max(i - 1, 0), j), G.dy)):
            if comp == 0.0:
                continue
            up = a_idx if comp > 0 else b_idx
            c = abs(comp) / step
            diag += c
            if idx[up] >= 0:
                rows.append(k); cols.append(idx[up]); vals.append(-c)
            else:
                diag -= c
        rows.append(k); cols.append(k); vals.append(diag); b[k] = rhs
    A = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n))
    x = spsolve(A, b)
    th = np.full((MR, MC), np.nan); th[sea] = x
    lo = float(T_loc[sea].min())
    ok = bool(x.max() <= max(T_in, float(T_loc[sea].max())) + 1e-6 and x.min() >= lo - 1e-6)
    return th, ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b-sea", type=float, required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    B_SEA = a.b_sea
    GEN = RF / f"l4_overflow_20260922_v1_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    core = np.load(CORE)
    SST0, T_env = core["SST"].astype(float), core["T_env"].astype(float)
    ug, vg, LAT = core["u"].astype(float), core["v"].astype(float), core["lat"]
    oc, oc_meta = CL.load("ocean_psi", purpose="solve", expect_keys=["land", "H_m"])
    land = oc["land"]; ocean = ~land; H_m = oc["H_m"].astype(float)
    MR, MC = SST0.shape
    G = Grid(LAT, MC)
    LON = (np.arange(MC) + 0.5) * 360.0 / MC
    LA = np.repeat(LAT[:, None], MC, 1)
    usable = ocean & (np.abs(np.cos(np.radians(LAT))) > 5e-3)[:, None]

    A_oc, F_s = seasonal_amplitude(LAT)
    i60 = int(np.argmin(np.abs(LAT - 60)))
    dS = S_OCEAN * (H_ICE / H_MIX) * (1 - S_ICE / S_OCEAN)
    drho_hal = RHO_W * BETA_S * dS
    f_sill = 2 * OMEGA * math.sin(math.radians(58.0))
    lam = B_SEA / C_SLAB
    print("=" * 78)
    print(f"STEP 7b -- Northern Sea Walls overflow on the three sectors   B_SEA = {B_SEA}")
    print("=" * 78)
    print(f"  ocean psi {oc_meta['version']} [{oc_meta['status']}]; core = thermal core v2")
    print(f"  seasonal slab: omega*C = {OMEGA_YR*C_SLAB:.1f} W/m2/K (Earth ~61); "
          f"half-amplitude at 60N {A_oc[i60]:.2f} C (forcing {F_s[i60]:.0f} W/m2)")
    print(f"  brine: dS {dS:.3f} psu -> drho {drho_hal:.4f} kg/m3, full strength")

    annulus = ocean & (LA >= RING_S) & (LA < RING_N)
    amb = usable & (LA >= 45.0) & (LA < 52.0)
    geo = {}
    for name, (w, e) in SECTORS.items():
        sea = annulus & lonband(LON, w, e)[None, :]
        mouth = sea & (np.abs(LA - RING_S) < 1.2) & \
            lonband(LON, (w + MOUTH_INSET) % 360, (e - MOUTH_INSET) % 360)[None, :]
        geo[name] = dict(sea=sea, mouth=mouth, band=lonband(LON, w, e)[None, :])

    SST = SST0.copy()
    history = []
    for p in range(1, MAX_PASS + 1):
        T_win = np.maximum(SST - A_oc[:, None], T_FREEZE)
        secs, SST_new = {}, SST0.copy()
        for name, gm in geo.items():
            sea, mouth = gm["sea"], gm["mouth"]
            area = float(G.AR[sea].sum())
            form = sea & (T_win <= T_FREEZE + 0.05)
            a_form = float(G.AR[form].sum())
            src = form if a_form > 0.02 * area else sea
            ab = amb & gm["band"]
            T_in = float(np.average(SST0[ab], weights=G.AR[ab]))
            T_win_amb = np.maximum(SST0 - A_oc[:, None], T_FREEZE)
            sig_amb = float(np.average(sigma(T_win_amb[ab]), weights=G.AR[ab]))
            sig_src = float(np.average(sigma(T_win[src]), weights=G.AR[src]))
            d_sig = max(sig_src - sig_amb, 0.05) + drho_hal
            gp = G_CE * d_sig / RHO_W
            h_pool = min(float(np.mean(np.clip(H_m[sea] - SILL_M, 0, 800))), 400.0)
            h_pool_crest = min(float(np.mean(np.clip(H_m[sea] - CREST_M, 0, 800))), 400.0)
            Q_chan = N_MOUTHS * gp * h_pool ** 2 / (2 * f_sill) * ENTRAIN
            Q_form = a_form * H_MIX / YEAR_S
            Q = min(Q_chan, Q_form)
            T_out = float(np.average(T_win[src], weights=G.AR[src]))
            dT_io = max(T_in - T_out, 0.5)
            heat_budget = RHO_W * CP_W * Q * dT_io

            h_sea = min(Q * 3.0 * 3.156e7 / max(area, 1.0), SILL_M) if Q > 0 else H_MIX
            h_sea = max(h_sea, H_MIX)
            uo, vo, lim = overturning_limb(G, sea, mouth, Q, h_sea)
            mu = Q / max(float(G.AR[mouth].sum()) * h_sea, 1.0)
            th, mp = sea_solve(G, sea, mouth, np.where(sea, ug + uo, 0.0),
                               np.where(sea, vg + vo, 0.0), T_env, lam, mu, T_in)
            th = np.maximum(th, T_FREEZE)
            delivered = float((B_SEA * np.maximum(th - T_env, 0.0) * G.AR)[sea].sum())
            SST_new = np.where(sea, th, SST_new)
            secs[name] = dict(
                area_Msqmi=round(area / 2.59e12, 2), ice_forming_frac=round(a_form / area, 3),
                T_in_C=round(T_in, 2), T_out_winter_C=round(T_out, 2),
                d_sigma=round(d_sig, 4), g_prime=round(gp, 5),
                h_pool_m=round(h_pool, 0), h_pool_at_crest_m=round(h_pool_crest, 0),
                Q_channel_Sv=round(Q_chan / 1e6, 2), Q_formation_Sv=round(Q_form / 1e6, 2),
                Q_Sv=round(Q / 1e6, 2),
                limited_by="channel" if Q_chan <= Q_form else "formation",
                heat_budget_PW=round(heat_budget / 1e15, 3),
                heat_delivered_PW=round(delivered / 1e15, 3),
                h_limb_m=round(h_sea, 0), mu_per_day=round(mu * 86400, 4),
                limb=lim, max_principle=mp,
                sea_mean_SST_C=round(float(np.average(th[sea], weights=G.AR[sea])), 2),
                sea_mean_core_C=round(float(np.average(SST0[sea], weights=G.AR[sea])), 2))
        prev = history[-1]["secs"] if history else None
        dQ = max(abs(secs[k]["Q_Sv"] - prev[k]["Q_Sv"]) / max(secs[k]["Q_Sv"], 0.01)
                 for k in secs) if prev else 1.0
        dT = float(np.nanmax(np.abs(SST_new - SST)[annulus])) if prev else 99.0
        history.append(dict(pass_=p, secs=secs, dQ=dQ, dT=dT))
        tQ = sum(s["Q_Sv"] for s in secs.values())
        print(f"  pass {p:2d}: overflow {tQ:6.2f} Sv  budget "
              f"{sum(s['heat_budget_PW'] for s in secs.values()):.3f} PW  delivered "
              f"{sum(s['heat_delivered_PW'] for s in secs.values()):.3f} PW  "
              f"dQ {100*dQ:6.2f}%  dSST {dT:6.3f} C")
        SST = SST_new
        if prev and dQ < TOL_Q and dT < TOL_T:
            print(f"  CONVERGED at pass {p}")
            break
    converged = history[-1]["dQ"] < TOL_Q and history[-1]["dT"] < TOL_T
    if not converged:
        print("  !! NOT CONVERGED within the pass limit")

    print("\n  per sea (final pass):")
    for k, s in history[-1]["secs"].items():
        print(f"    {k:11s} {s['area_Msqmi']:5.2f} M sq mi  ice-forming "
              f"{100*s['ice_forming_frac']:3.0f}%  T_in {s['T_in_C']:+5.2f}  "
              f"Q {s['Q_Sv']:5.2f} Sv ({s['limited_by']})  budget {s['heat_budget_PW']:.3f}"
              f" / delivered {s['heat_delivered_PW']:.3f} PW  sea SST "
              f"{s['sea_mean_core_C']:+.2f} -> {s['sea_mean_SST_C']:+.2f}  "
              f"limb mass {s['limb']['mass_Sv']}/{s['limb']['expect_Sv']} Sv  "
              f"maxP {'OK' if s['max_principle'] else 'VIOLATED'}")

    # (ii) zonal anomaly of the overflow's addition
    added = np.where(annulus, SST - SST0, 0.0)
    SST_anom = SST0.copy()
    for i in range(MR):
        m = usable[i]
        if m.any() and annulus[i].any():
            SST_anom[i, m] = SST0[i, m] + added[i, m] - added[i, m].mean()
    SST_anom = np.where(ocean, np.maximum(SST_anom, T_FREEZE), np.nan)
    SST_abs = np.where(ocean, SST, np.nan)
    SST0n = np.where(ocean, SST0, np.nan)
    T_win_fin = np.where(ocean, np.maximum(SST_abs - A_oc[:, None], T_FREEZE), np.nan)

    own = NR.owner_on_solver_grid(MR, MC)

    def coast_mask(code, lo, hi, side=None):
        body = (own == code) & land
        near = ndimage.binary_dilation(body, np.ones((5, 5))) & usable & (LA >= lo) & (LA < hi)
        if side:
            keep = np.zeros_like(near)
            for i, j in zip(*np.where(near)):
                e = any(body[i, (j + k) % MC] for k in (1, 2))
                w = any(body[i, (j - k) % MC] for k in (1, 2))
                if (side == "west" and e and not w) or (side == "east" and w and not e):
                    keep[i, j] = True
            near = keep
        return near

    rows = []
    print("\n  NORTHERN COASTS, annual SST (C)   [T5 target ~9.5-11.3 at the northern coasts]")
    print(f"    {'coast':20s}{'core':>8}{'(i) abs':>10}{'(ii) anom':>11}{'winter(i)':>11}"
          f"{'in sea':>8}")
    for nm, code, side in (("L/P west", 7, "west"), ("L/P east", 7, "east"),
                           ("Sironia", 9, None), ("Maris", 8, None), ("Kal Torith", 3, None)):
        for lo, hi in ((55, 65), (65, 75)):
            m = coast_mask(code, lo, hi, side)
            if not m.any():
                continue
            r = dict(coast=f"{nm} {lo}-{hi}N", cells=int(m.sum()),
                     core=round(float(np.nanmean(SST0n[m])), 2),
                     absolute=round(float(np.nanmean(SST_abs[m])), 2),
                     anomaly=round(float(np.nanmean(SST_anom[m])), 2),
                     winter_abs=round(float(np.nanmean(T_win_fin[m])), 2),
                     frac_in_seas=round(float(annulus[m].mean()), 2))
            rows.append(r)
            print(f"    {r['coast']:20s}{r['core']:>+8.2f}{r['absolute']:>+10.2f}"
                  f"{r['anomaly']:>+11.2f}{r['winter_abs']:>+11.2f}{100*r['frac_in_seas']:>7.0f}%")
    ice_core = float((SST0n[annulus] <= T_FREEZE + 1e-6).mean())
    ice_abs = float((T_win_fin[annulus] <= T_FREEZE + 1e-6).mean())
    ice_core_w = float((np.maximum(SST0 - A_oc[:, None], T_FREEZE)[annulus] <= T_FREEZE + 1e-6).mean())
    print(f"\n  annulus ice: annual-floor {100*ice_core:.0f}% (core) ; winter-freezing "
          f"{100*ice_core_w:.0f}% (core) -> {100*ice_abs:.0f}% (with overflow)")
    tQ = sum(s["Q_Sv"] for s in history[-1]["secs"].values())
    tH = sum(s["heat_budget_PW"] for s in history[-1]["secs"].values())
    tD = sum(s["heat_delivered_PW"] for s in history[-1]["secs"].values())
    print(f"  canon compare: overflow {tQ:.1f} Sv (canon 32 = 10.7/sea); heat budget "
          f"{tH:.2f} PW, delivered {tD:.2f} PW (canon 1.3 PW)")

    GEN.mkdir(parents=True)
    np.savez_compressed(GEN / "overflow_v1.npz",
                        SST_absolute=np.nan_to_num(SST_abs).astype(np.float32),
                        SST_anomaly=np.nan_to_num(SST_anom).astype(np.float32),
                        T_winter_absolute=np.nan_to_num(T_win_fin).astype(np.float32),
                        A_seasonal=A_oc.astype(np.float32), lat=LAT)
    (GEN / "report.json").write_text(json.dumps(dict(
        producer="c1_l4_overflow_v1.py", date=str(date.today()),
        authority="step 7b; author 'three sectors as the three seas' (R64)",
        B_SEA=B_SEA, converged=converged, passes=len(history),
        convergence=[dict(pass_=h["pass_"], dQ=h["dQ"], dT=h["dT"],
                          Q_Sv=sum(s["Q_Sv"] for s in h["secs"].values())) for h in history],
        seas=history[-1]["secs"], coasts=rows,
        totals=dict(Q_Sv=tQ, heat_budget_PW=tH, heat_delivered_PW=tD,
                    annulus_winter_ice_core=ice_core_w, annulus_winter_ice=ice_abs),
        constants=dict(B_SEASONAL=B_SEASONAL, H_MIX=H_MIX, sill_m=SILL_M, crest_m=CREST_M,
                       entrain=ENTRAIN, H_ice=H_ICE, drho_haline=drho_hal,
                       omegaC=OMEGA_YR * C_SLAB, A60_C=float(A_oc[i60]),
                       mouth_inset_deg=MOUTH_INSET),
        caveat="(i) absolute double-counts against D_mid 0.80; (ii) zonal anomaly "
               "is a lower bound; the step-8 matched run resolves it",
        input_graph=CL.provenance()), indent=1, default=float), encoding="utf-8")
    print(f"\nwrote {GEN.name}/")


if __name__ == "__main__":
    main()
