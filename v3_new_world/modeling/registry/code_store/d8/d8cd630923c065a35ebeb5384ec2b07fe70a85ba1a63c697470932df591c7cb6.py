#!/usr/bin/env python3
"""
c1_l4_thermal_core_v2.py  --  step 7, the PORTABLE thermal core, run WITHOUT
any northern overflow (author: "Core first, then rebuild overflow").

WHAT THIS IS
------------
The three generic pieces of the legacy chain, ported onto the new map:

  1. thermo_constants_v20  -- h0 and g'(phi), RE-DERIVED here (F08: "methods
                              travel; 318 m and the old g' profile do not").
  2. l4_thermocline_v20    -- the 1.5-layer Luyten-Pedlosky-Stommel thermocline
                              h^2 = h0^2 + 2 f psi' / g', giving the layer-mean
                              velocity that actually advects heat.
  3. l4_advect_relax_v20   -- the bounded upwind advection-relaxation SST solve
                              u.grad(theta) + lambda theta = lambda T_env.

WHAT IS DELIBERATELY NOT HERE
-----------------------------
sst_overturning / sea_temperature / q_ocean: the Northern Sea Walls overflow.
Its own VERSION_LOG entry (v21/v22) records that loop as NON-CONVERGENT, and
it assumes three walled seas the new map does not have (bed v7: 14 fragments).

**PRE-DECLARED EXPECTATION, so a cold north is not mistaken for a finding.**
The v3 build method states: "a barotropic + 1.5-layer model structurally
cannot make the Norway-style northern warming ... the northern coastal warmth
is delivered by the Sea-Walls overflow parameterization." This baseline
therefore SHOULD come out too cold for T5 in absolute terms. What it can
measure is the east-west ASYMMETRY the gyres impose -- which coast of L/P is
the warm one -- and, later, what the overflow adds when it is rebuilt.

TWO TRAPS IN A NAIVE PORT, both handled explicitly
--------------------------------------------------
(A) THE psi GAUGE. h^2 = h0^2 + 2 f psi / g' depends on the ABSOLUTE value of
    psi, but psi's zero is an arbitrary gauge (v6 puts it on Polnaria, so the
    whole ocean reads 0..234 Sv). Used directly, every southern cell (f < 0,
    psi > 0) drives h^2 negative and falsely outcrops. LPS needs psi referenced
    to each basin's EASTERN BOUNDARY, where h = h0 (Parsons/LPS). So psi' is
    formed per row, per zonal ocean segment, as psi minus psi at that segment's
    eastern end. A full-ring row (no eastern boundary -- the circumpolar band)
    is referenced to its own zonal mean, and is where LPS is weakest; that is
    reported.

(B) DOUBLE-COUNTING. The EBM's diffusion D already carries the ZONAL-MEAN
    poleward heat transport. Adding ocean advection on top counts it twice --
    the legacy v19 log names exactly this error. So the ocean anomaly enters as
    a ZONAL ANOMALY ONLY: it can make one coast warmer than another at the same
    latitude, but it cannot change the zonal mean the EBM set.

v2 FIXES a defect in v1: the zonal-anomaly step subtracts a row mean AFTER
the bounded upwind solve, which breaks the maximum principle that solve
guarantees -- v1 reported L/P coastal SSTs of -2.5 C, below seawater's
freezing point. SST below T_FREEZE is sea ice; v2 floors it there and reports
the ice-covered fraction instead of hiding it. v2 also reports coasts in
latitude BANDS, since averaging a coast from 55 to 81 N blurs the latitudes
that matter for a Scandinavian analogue (roughly 55-71 N).

v3 (R66-6, D08) = v2 + --freeze / --purpose / --tag, so the experiment
chain reads its own psi through an _exp_ freeze. Defaults reproduce v2.

Run:  python c1_l4_thermal_core_v3.py --tag base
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
import c1_greenhouse_tunes_v1 as EBM
import c1_ocean_north_read_v1 as NR

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"

R_M = M.RADIUS_KM * 1000.0
OMEGA = 2 * np.pi / (27.947 * 3600)          # sidereal day (R51-1)
G_CE = 1.198 * 9.80665                       # R53-1
RHO_W, CP_W = 1027.0, 3990.0
RHO_A = 1.225 * 1.15
CD = 1.3e-3
H_MIN, H_MAX = 100.0, 1500.0
DRHO_FLOOR = 2.0e-3                          # haline floor (legacy, Arctic halocline)
T_FREEZE = -1.9
H_MIX = 75.0
V_SMOOTH_KM, V_CAP = 200.0, 1.50
# B_EFF is the CONTESTED constant F08 names ("B_SEA": 15 in the runner, 3.1 in
# the advective solve). The loader refuses to hand it out. 3.1 is the value the
# legacy ADVECTIVE solve used and derived its lambda from; 15 belongs to the
# walled-sea absorption, which is not in this core. Set explicitly, declared,
# and flagged for sensitivity.
B_EFF = 3.1
LAMBDA = B_EFF / (RHO_W * CP_W * H_MIX)
G_TUNE, D_MID_TUNE = 1.05, 0.80              # R55


def alpha_sw(T):
    """UNESCO-fit seawater thermal expansion, per K (legacy, unchanged)."""
    T = np.clip(T, -2.0, 32.0)
    return 5.2e-5 + 8.1e-6 * T - 5.4e-8 * T ** 2


def h0_scaling(f_, W_e, L_x, beta_, gp):
    return math.sqrt(2.0 * f_ ** 2 * W_e * L_x / (beta_ * gp))


def zonal_segments(row_ocean):
    """Contiguous ocean runs in one row, as index arrays, wrapping in lon.
    Returns (segments, is_full_ring)."""
    MC = row_ocean.size
    if row_ocean.all():
        return [np.arange(MC)], True
    start = int(np.argmin(row_ocean))
    order = (np.arange(MC) + start) % MC
    segs, cur = [], []
    for c in order:
        if row_ocean[c]:
            cur.append(c)
        elif cur:
            segs.append(np.array(cur)); cur = []
    if cur:
        segs.append(np.array(cur))
    return segs, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    GEN = RF / f"l4_thermal_core_20260922_v3_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")

    # ---------------- inputs, all through the F08 loader --------------------
    oc, oc_meta = CL.load("ocean_psi", purpose=a.purpose, freeze_path=FZ,
                          expect_keys=["psi", "land", "H_m", "lat"])
    w, w_meta = CL.load("winds", purpose=a.purpose, freeze_path=FZ,
                        expect_keys=["taux", "tauy", "curl", "lat"])
    psi = oc["psi"].astype(np.float64)
    land = oc["land"]
    ocean = ~land
    H_col = oc["H_m"].astype(np.float64)
    LAT = oc["lat"].astype(np.float64)
    MR, MC = psi.shape
    LON = np.arange(MC) * 360.0 / MC
    LA = np.repeat(LAT[:, None], MC, 1)
    phi = np.radians(LAT)
    cosp = np.cos(phi)
    f = 2 * OMEGA * np.sin(phi)
    beta = 2 * OMEGA * cosp / R_M
    dy = R_M * np.radians(180.0 / MR)
    dx = R_M * np.maximum(np.abs(cosp), 5e-3) * np.radians(360.0 / MC)
    print("=" * 76)
    print("STEP 7 -- the portable thermal core, NO overflow")
    print("=" * 76)
    print(f"  ocean psi {oc_meta['version']} [{oc_meta['status']}]  "
          f"winds {w_meta['version']} [{w_meta['status']}]")

    # winds (world frame 481x1024) -> solver grid, as the L4 port does
    lat_w = w["lat"]

    def regrid(field2d):
        Hs, Ws = field2d.shape
        src_lon = np.arange(Ws) * 360.0 / Ws
        inlon = np.empty((Hs, MC))
        for r in range(Hs):
            inlon[r] = np.interp(LON, src_lon, field2d[r], period=360.0)
        out = np.empty((MR, MC))
        for c in range(MC):
            out[:, c] = np.interp(LAT, lat_w[::-1], inlon[::-1, c])
        return out
    tx, ty, curl = regrid(w["taux"]), regrid(w["tauy"]), regrid(w["curl"])

    # ---------------- T_env: the R55 EBM, g = 1.05, D_mid = 0.80 ------------
    EBM.D_MID = D_MID_TUNE
    EBM._CACHE.clear()
    target = EBM.T_AIRLESS_C + G_TUNE * EBM.EARTH_GH_K
    A = EBM.bisect_A(EBM.S0_CEAROI, target)
    T_ebm, _ = EBM.solve(EBM.S0_CEAROI, A, EBM.OBL)
    T_zonal = np.interp(LAT, EBM._lat, T_ebm)
    T_ocean_zonal = np.maximum(T_zonal, T_FREEZE)
    T_env = np.repeat(T_ocean_zonal[:, None], MC, 1)
    print(f"  T_env: R55 EBM g={G_TUNE}, D_mid={D_MID_TUNE}, mean "
          f"{T_ebm.mean():.2f} C (target {target:.2f})")

    # ---------------- g'(phi), re-derived -----------------------------------
    rows_with_ocean = ocean.any(1)
    T_abyss = float(T_ocean_zonal[rows_with_ocean].min())
    dT = np.maximum(T_ocean_zonal - T_abyss, 0.0)
    drho = alpha_sw(T_ocean_zonal) * dT
    n_floor = int(np.sum(rows_with_ocean & (drho < DRHO_FLOOR)))
    g_prime = G_CE * np.maximum(drho, DRHO_FLOOR)
    flo = LAT[rows_with_ocean & (drho < DRHO_FLOOR)]
    print(f"  g': T_abyss {T_abyss:.2f} C; range {g_prime.min():.4f}-"
          f"{g_prime.max():.4f} m/s2; haline floor on {n_floor} rows "
          f"(|lat| >= {np.abs(flo).min():.1f})")

    # ---------------- h0, re-derived, Earth-benchmark gated -----------------
    OM_E, R_E = 7.2921e-5, 6.371e6
    f30e = 2 * OM_E * math.sin(math.radians(30.0))
    b30e = 2 * OM_E * math.cos(math.radians(30.0)) / R_E
    h0_earth = h0_scaling(f30e, 30.0 / (365 * 86400.0), 5.0e6, b30e, 0.020)
    print(f"  h0 EARTH benchmark {h0_earth:.0f} m (observed 300-500)  "
          f"{'PASS' if 300 <= h0_earth <= 500 else 'FAIL'}")
    if not (300 <= h0_earth <= 500):
        raise SystemExit("Earth benchmark failed; h0 scaling not trustworthy")
    band_rows = np.where((LAT > 12) & (LAT < 40))[0]
    We, Lx = [], []
    for i in band_rows:
        c = curl[i][ocean[i]]
        if c.size:
            wv = c / (RHO_W * f[i])
            down = -wv[wv < 0]
            if down.size:
                We.append(float(np.median(down)))
        segs, full = zonal_segments(ocean[i])
        if not full:
            Lx += [len(s) * dx[i] for s in segs if len(s) >= 8]
    W_E = float(np.median(We))
    L_X = float(np.mean(Lx))
    i25 = int(np.argmin(np.abs(LAT - 25.0)))
    H0 = h0_scaling(f[i25], W_E, L_X, beta[i25], g_prime[i25])
    print(f"  h0 CEAROI: W_e {W_E*365*86400:.1f} m/yr, L_x {L_X/1e3:,.0f} km, "
          f"g'(25N) {g_prime[i25]:.4f}  ->  h0 = {H0:.0f} m  "
          f"(legacy old-map value 318 m, NOT reused)")

    # ---------------- (A) psi referenced to each basin's EASTERN boundary --
    psi_ref = np.zeros_like(psi)
    ring_rows = 0
    for i in range(MR):
        if not ocean[i].any():
            continue
        segs, full = zonal_segments(ocean[i])
        if full:
            psi_ref[i] = psi[i] - psi[i].mean()
            ring_rows += 1
            continue
        for s in segs:
            psi_ref[i, s] = psi[i, s] - psi[i, s[-1]]   # s[-1] is the EASTERN end
    print(f"  psi referenced to eastern boundaries; {ring_rows} full-ring rows "
          f"(circumpolar band) referenced to their zonal mean")

    h_sq = H0 ** 2 + 2.0 * (f / g_prime)[:, None] * psi_ref
    outcrop = ocean & (h_sq <= 0.0)
    h = np.where(ocean, np.sqrt(np.clip(h_sq, H_MIN ** 2, H_MAX ** 2)), 0.0)
    h_eff = np.where(outcrop, H_col, h)
    band_rep = {}
    for lo, hi in ((60, 90), (45, 60), (15, 45), (-15, 15), (-45, -15),
                   (-60, -45), (-90, -60)):
        m = ocean & (LA > lo) & (LA <= hi)
        if m.any():
            band_rep[f"{lo}..{hi}"] = round(float(outcrop[m].mean()), 3)
    print("  outcrop fraction by band: " + "  ".join(
        f"{k} {100*v:.0f}%" for k, v in band_rep.items()))

    # ---------------- layer-mean velocity (geostrophic + Ekman layer) ------
    u_tr = np.zeros_like(psi)
    u_tr[1:-1] = -(psi[:-2] - psi[2:]) / (2.0 * dy)     # row runs SOUTH: -d/dy
    v_tr = (np.roll(psi, -1, 1) - np.roll(psi, 1, 1)) / (2.0 * dx[:, None])
    hs = np.where(h_eff > 0, h_eff, 1.0)
    f_safe = np.where(np.abs(f) < 1e-5, 1e-5 * np.where(f >= 0, 1, -1), f)[:, None]
    Mx, My = ty / RHO_W / f_safe, -tx / RHO_W / f_safe  # Ekman transport
    u = np.where(ocean, (u_tr + Mx) / hs, 0.0)
    v = np.where(ocean, (v_tr + My) / hs, 0.0)
    cell_km = dy / 1000.0
    sig = V_SMOOTH_KM / cell_km
    u = ndimage.gaussian_filter(u, sig, mode=("nearest", "wrap"))
    v = ndimage.gaussian_filter(v, sig, mode=("nearest", "wrap"))
    sp = np.hypot(u, v)
    fac = np.where(sp > V_CAP, V_CAP / np.maximum(sp, 1e-12), 1.0)
    capped = float((fac[ocean] < 1).mean())
    u *= fac; v *= fac
    print(f"  layer velocity: p50 {100*np.median(sp[ocean]):.1f} cm/s, "
          f"p99 {100*np.percentile(sp[ocean],99):.0f} cm/s; "
          f"{100*capped:.2f}% of ocean capped at {V_CAP} m/s")

    # ---------------- the bounded upwind advection-relaxation solve --------
    usable = ocean & (np.abs(cosp) > 5e-3)[:, None]
    idx = -np.ones((MR, MC), np.int64)
    n = int(usable.sum()); idx[usable] = np.arange(n)
    rows, cols, vals = [], [], []
    b = np.zeros(n)
    for i in range(MR):
        for j in range(MC):
            k = idx[i, j]
            if k < 0:
                continue
            diag = LAMBDA
            uu, vv = u[i, j], v[i, j]
            if uu != 0:
                ju = (j - 1) % MC if uu > 0 else (j + 1) % MC
                c = abs(uu) / dx[i]
                diag += c
                ku = idx[i, ju]
                if ku >= 0:
                    rows.append(k); cols.append(ku); vals.append(-c)
                else:
                    diag -= c                     # no-flux: upstream = self
            if vv != 0:
                iu = i + 1 if vv > 0 else i - 1   # northward flow comes from the SOUTH row
                c = abs(vv) / dy
                diag += c
                ku = idx[iu, j] if 0 <= iu < MR else -1
                if ku >= 0:
                    rows.append(k); cols.append(ku); vals.append(-c)
                else:
                    diag -= c
            rows.append(k); cols.append(k); vals.append(diag)
            b[k] = LAMBDA * T_env[i, j]
    Amat = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n))
    x = spsolve(Amat, b)
    resid = float(np.abs(Amat @ x - b).max() / max(np.abs(b).max(), 1e-30))
    lo_, hi_ = float(T_env[usable].min()), float(T_env[usable].max())
    maxp = bool(x.min() >= lo_ - 1e-6 and x.max() <= hi_ + 1e-6)
    print(f"  advect-relax: residual {resid:.1e}; maximum principle "
          f"{'HOLDS' if maxp else 'VIOLATED'} (theta in [{x.min():.2f}, "
          f"{x.max():.2f}] vs T_env [{lo_:.2f}, {hi_:.2f}])")
    theta = np.zeros((MR, MC)); theta[usable] = x
    Tp = np.where(usable, theta - T_env, 0.0)

    # ---------------- (B) ZONAL ANOMALY ONLY: no double count ---------------
    Tp_anom = np.zeros_like(Tp)
    for i in range(MR):
        m = usable[i]
        if m.any():
            Tp_anom[i, m] = Tp[i, m] - Tp[i, m].mean()
    raw_zonal_mean_removed = float(np.abs([Tp[i, usable[i]].mean()
                                           for i in range(MR) if usable[i].any()]).max())
    SST_raw = T_env + Tp_anom
    ice = usable & (SST_raw < T_FREEZE)
    SST = np.where(ocean, np.maximum(SST_raw, T_FREEZE), np.nan)
    print(f"  SST floored at {T_FREEZE} C (sea ice) on "
          f"{100*ice[usable].mean():.1f}% of ocean; v1 left these sub-freezing")
    conv = B_EFF * Tp_anom
    cell_area = (R_M ** 2) * np.radians(360.0 / MC) * np.abs(
        np.sin(np.radians(LAT + 90.0 / MR)) - np.sin(np.radians(LAT - 90.0 / MR)))
    AR = np.repeat(cell_area[:, None], MC, 1)
    gross = float((np.abs(conv) * AR)[usable].sum() / 1e15)
    print(f"  zonal-mean ocean anomaly removed (max {raw_zonal_mean_removed:.2f} C "
          f"per row) -- the EBM's D already carries it")
    print(f"  ocean heat redistribution (zonal anomaly): gross {gross:.2f} PW, "
          f"net 0 by construction")

    # ---------------- the northern coasts -----------------------------------
    own = NR.owner_on_solver_grid(MR, MC)
    coasts = {}
    def coast(name, code, lat_lo, lat_hi, side=None):
        body = (own == code) & land
        near = (ndimage.binary_dilation(body, np.ones((5, 5))) & usable
                & (LA >= lat_lo) & (LA < lat_hi))
        if side:
            keep = np.zeros_like(near)
            for i, j in zip(*np.where(near)):
                e = any(body[i, (j + k) % MC] for k in (1, 2))
                wv = any(body[i, (j - k) % MC] for k in (1, 2))
                if side == "west" and e and not wv: keep[i, j] = True
                if side == "east" and wv and not e: keep[i, j] = True
            near = keep
        if near.any():
            coasts[f"{name} {lat_lo:.0f}-{lat_hi:.0f}N"] = dict(
                sst_C=round(float(np.mean(SST[near])), 2),
                anomaly_C=round(float(np.mean(Tp_anom[near])), 2),
                zonal_env_C=round(float(np.mean(T_env[near])), 2),
                ice_frac=round(float(ice[near].mean()), 3),
                cells=int(near.sum()))
    for lo_b, hi_b in ((55, 65), (65, 75)):
        coast("L/P west", 7, lo_b, hi_b, "west")
        coast("L/P east", 7, lo_b, hi_b, "east")
        coast("Sironia", 9, lo_b, hi_b)
        coast("Maris", 8, lo_b, hi_b)
        coast("Kal Torith", 3, lo_b, hi_b)
    print()
    print("  NORTHERN COASTS (annual SST, zonal-anomaly core, NO overflow):")
    print(f"    {'coast':22s}{'SST':>8}{'zonal':>8}{'anomaly':>9}{'ice':>7}")
    for k, c in coasts.items():
        print(f"    {k:22s}{c['sst_C']:+8.2f}{c['zonal_env_C']:+8.2f}"
              f"{c['anomaly_C']:+9.2f}{100*c['ice_frac']:6.0f}%")
    for band in ("55-65N", "65-75N"):
        wk, ek = f"L/P west {band}", f"L/P east {band}"
        if wk in coasts and ek in coasts:
            d_we = coasts[wk]["sst_C"] - coasts[ek]["sst_C"]
            print(f"  L/P WEST minus EAST, {band}: {d_we:+.2f} C")

    GEN.mkdir(parents=True)
    np.savez_compressed(GEN / "thermal_core_v1.npz",
                        SST=np.nan_to_num(SST).astype(np.float32),
                        T_anom=Tp_anom.astype(np.float32),
                        T_env=T_env.astype(np.float32), h=h.astype(np.float32),
                        outcrop=outcrop, ice=ice, u=u.astype(np.float32),
                        v=v.astype(np.float32), lat=LAT)
    (GEN / "report.json").write_text(json.dumps(dict(
        producer="c1_l4_thermal_core_v3.py", tag=a.tag, date=str(date.today()),
        authority="step 7 (R63-6 path: core first, overflow later)",
        overflow="NOT INCLUDED - pre-declared: the north SHOULD read too cold",
        constants=dict(h0_m=round(H0, 1), h0_earth_benchmark_m=round(h0_earth, 1),
                       W_e_m_per_yr=round(W_E * 365 * 86400, 2),
                       L_x_km=round(L_X / 1e3, 0), T_abyss_C=round(T_abyss, 2),
                       g_prime_range=[round(float(g_prime.min()), 5),
                                      round(float(g_prime.max()), 5)],
                       haline_floor_rows=n_floor, B_EFF=B_EFF,
                       B_EFF_note="CONTESTED (F08); set explicitly, the "
                                  "advective value; sensitivity not yet run",
                       H_mix_m=H_MIX, lambda_per_s=LAMBDA,
                       greenhouse=G_TUNE, D_mid=D_MID_TUNE),
        diagnostics=dict(advect_relax_residual=resid,
                         maximum_principle=maxp,
                         outcrop_by_band=band_rep, capped_frac=capped,
                         gross_redistribution_PW=round(gross, 3),
                         ice_covered_ocean_frac=round(float(ice[usable].mean()), 4),
                         full_ring_rows_zonal_mean_ref=ring_rows),
        coasts=coasts,
        input_graph=CL.provenance(FZ)), indent=1), encoding="utf-8")
    print(f"\nwrote {GEN.name}/")


if __name__ == "__main__":
    main()
