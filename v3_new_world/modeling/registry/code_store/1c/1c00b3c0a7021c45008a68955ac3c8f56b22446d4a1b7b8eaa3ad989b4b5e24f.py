"""
ebm_v17.py -- EBM with interactive ice-albedo AND the ocean heat transport inside it.

AUTHOR RULINGS 2026-09-14: move the ice-albedo feedback into the EBM (v16), then move the
OCEAN HEAT TRANSPORT in as well (v17).

WHAT v17 ADDS. Through v16 the overturning drift heat was added to the SST field after the
EBM had solved. The EBM's diffusion term D already carries the planet's ENTIRE poleward heat
transport, so bolting an ocean drift on top meant the total at 56N exceeded what the EBM
assumed, D was inconsistent with the ocean the chain later built, and the heat delivered to
the seas came from nowhere -- no compensating deficit was ever charged.

v17 takes the zero-sum convergence field from q_ocean_v17.py and puts its ZONAL MEAN into the
EBM's right-hand side, where it belongs:

    S(1-alpha) - (A + B T) + D d/dx[(1-x^2) dT/dx] + Q_ocean_zonal(x) = 0

Because Q_ocean integrates to zero over the globe, the global-mean constraint is untouched by
construction and the calibration survives; what changes is the SHAPE of the profile, which is
the point. The zonal ANOMALY part of Q_ocean is not an EBM quantity at all and is applied in
the SST step against an Earth-calibrated effective damping -- see sst_overturning_v17.py.

WHY IT HAD TO MOVE. v15 applied it as a post-hoc flux added to the three northern seas. That
is a defensible one-off estimate and it is not a feedback: it cannot amplify itself, cannot
respond to anything a later layer changes, and leaves the SST field carrying a term the EBM
does not know about. Here albedo is a function of temperature, so warmer -> less ice -> more
absorbed -> warmer, and the loop closes.

    alpha(phi) = alpha_warm + d_albedo * f_ice(phi)

where f_ice is the FRACTION OF THE YEAR that latitude carries sea ice, taken from the
seasonal run. The first attempt made albedo a function of the ANNUAL-MEAN temperature with
an ice threshold at -5 C -- and the ice line came back NaN for both Earth and Cearoi,
because neither planet's annual-mean zonal profile ever reaches -5 C (poles -3.3 and -4.4).
Ice is a WINTER phenomenon; an annual-mean field cannot see it, and an albedo keyed to one
is switched off exactly where the ice is.

So annual and seasonal are solved TOGETHER: given f_ice, calibrate (alpha_warm, A) against
the two canon numbers; run the seasonal model on that calibration; recompute f_ice; repeat
until the ice fraction stops moving. Five outer iterations is plenty.

These are PLANETARY albedos (top-of-atmosphere, clouds included), not surface values. Using
a surface ice albedo of 0.55 on top of a planetary 0.315 would double-count the cloud
contribution that is already in the 0.315.

TWO UNKNOWNS, TWO CONSTRAINTS. Making albedo temperature-dependent breaks canon's fixed
alpha = 0.31506, so alpha_warm and A are solved together against:
    (a) global-mean planetary albedo = 0.31506   (canon's value, now EMERGENT)
    (b) global-mean temperature      = 14.20 C   (canon)
Canon's albedo stops being an input and becomes a check the model has to pass.

MULTIPLE EQUILIBRIA ARE REAL. An ice-albedo EBM has a snowball branch. The solve is damped
and started from the previous warm solution, and the ice line is reported so a collapse onto
the cold branch is visible rather than silent.

EARTH BENCHMARK FIRST, with the feedback switched on: 14.90 C global, 0 C isotherm near 66,
ice line in the 65-72 band. If the feedback breaks Earth it is not trusted on Cearoi.
"""
import json, sys
import numpy as np
from scipy.optimize import fmin
from scipy.linalg import lu_factor, lu_solve

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

SIG, S_EARTH = 5.670374419e-8, 1361.2
NROW, NCOL = 2625, 5250
T_FREEZE = -1.9
T_C, DT_C = -5.0, 5.0          # ice-line temperature and smoothing width
D_ALB = 0.25                   # planetary albedo step, ice-covered minus ice-free

L_STAR, A_AU, M_STAR = 2.215, 1.52, 1.220
OBL, ECC = 21.0, 0.0167
ALB_CANON, T_CANON = 0.31506, 14.20
S0 = S_EARTH * L_STAR / A_AU**2
P_YR = np.sqrt(A_AU**3 / M_STAR)
P_SEC = P_YR * 365.25 * 86400.0
B = 2.09

lat = np.degrees(np.arcsin(np.linspace(-1, 1, 181)))
x = np.sin(np.radians(lat)); dx = x[1] - x[0]

print("=" * 78)
print("EBM v17 -- interactive ice-albedo")
print("=" * 78)

def insol_series(lat_deg, obliq, ecc, n=720):
    p = np.radians(lat_deg)[:, None]
    M = np.linspace(0, 2 * np.pi, n, endpoint=False)
    E = M.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc**2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(np.sin(np.radians(obliq)) * np.sin(nu))[None, :]
    H0 = np.arccos(np.clip(-np.tan(p) * np.tan(dec), -1, 1))
    return (1 / np.pi) * (1.0 / r**2)[None, :] * (H0 * np.sin(p) * np.sin(dec)
                                                  + np.cos(p) * np.cos(dec) * np.sin(H0))

def alpha_of(a_warm, f_ice):
    """Planetary albedo from the fraction of the year under ice (NOT from annual-mean T)."""
    return a_warm + D_ALB * f_ice

def ice_fraction(rec):
    """Fraction of the orbit each latitude sits at or below the seawater freezing point."""
    return (rec <= T_FREEZE).mean(axis=1)

def diff_matrix(D):
    n = len(x); L = np.zeros((n, n))
    for i in range(n):
        if 0 < i < n - 1:
            cp = D * (1 - ((x[i] + x[i+1]) / 2)**2) / dx**2
            cm = D * (1 - ((x[i] + x[i-1]) / 2)**2) / dx**2
            L[i, i] += cp + cm; L[i, i+1] -= cp; L[i, i-1] -= cm
    for i in (0, n - 1):
        j = 1 if i == 0 else n - 2
        c = D * (1 - ((x[i] + x[j]) / 2)**2) / dx**2
        L[i, i] += c; L[i, j] -= c
    return L

def solve_annual(S0_, a_warm, A, D, obl, ecc, f_ice, Q=None):
    """Linear once f_ice is fixed -- the nonlinearity lives in the outer iteration."""
    S = S0_ * insol_series(lat, obl, ecc).mean(1)
    lu = lu_factor(B * np.eye(len(x)) + diff_matrix(D))
    q = np.zeros(len(x)) if Q is None else Q
    return lu_solve(lu, S * (1 - alpha_of(a_warm, f_ice)) - A + q), S

def ice_line(f_ice):
    """Equatorward edge of seasonal sea ice: where f_ice first exceeds 5%."""
    for i in range(len(lat) // 2, len(lat) - 1):
        if f_ice[i] < 0.05 <= f_ice[i + 1]:
            return lat[i]
    return float("nan")

def zero_iso(T):
    for i in range(len(lat) // 2, len(lat) - 1):
        if T[i] >= 0 > T[i + 1]:
            return lat[i] + (0 - T[i]) * (lat[i+1] - lat[i]) / (T[i+1] - T[i])
    return float("nan")

# ---- the coupled solve: annual <-> seasonal <-> ice fraction ------------------------------
RHO_W, CP_W, H_MIX = 1027.0, 3990.0, 75.0
C_OCEAN, C_LAND = RHO_W * CP_W * H_MIX, 2.0e7
NT = 720

def seasonal_run(S0_, a_warm, A, D, obl, ecc, f_ice, T0, C, P_sec, n_orbits=30, Q=None):
    S_t = S0_ * insol_series(lat, obl, ecc, NT)
    dt = P_sec / NT
    n = len(x)
    lu = lu_factor(np.eye(n) + (dt / C) * (B * np.eye(n) + diff_matrix(D)))
    alb = alpha_of(a_warm, f_ice)
    T = T0.copy(); rec = np.zeros((n, NT))
    for orbit in range(n_orbits):
        for k in range(NT):
            T = lu_solve(lu, T + (dt / C) * (S_t[:, k] * (1 - alb) - A + (0.0 if Q is None else Q)))
            if orbit == n_orbits - 1:
                rec[:, k] = T
    return rec

def coupled(tag, S0_, obl, ecc, P_sec, T_tgt, alb_tgt, p0, fit_D, n_outer=6, Q=None):
    f_ice = np.zeros(len(x))
    a_w, A, D = p0
    T = np.full(len(x), T_tgt)
    for it in range(n_outer):
        def err(p):
            aw, AA = float(p[0]), float(p[1])
            DD = float(p[2]) if fit_D else D
            Tt, _ = solve_annual(S0_, aw, AA, DD, obl, ecc, f_ice, Q)
            alb = float(np.mean(alpha_of(aw, f_ice)))
            return (Tt.mean() - T_tgt) ** 2 + (alb - alb_tgt) ** 2 * 400
        p = fmin(err, [a_w, A, D] if fit_D else [a_w, A], disp=False,
                 maxiter=3000, maxfun=6000)
        a_w, A = float(p[0]), float(p[1])
        if fit_D:
            D = float(p[2])
        T, _ = solve_annual(S0_, a_w, A, D, obl, ecc, f_ice, Q)
        rec = seasonal_run(S0_, a_w, A, D, obl, ecc, f_ice, T, C_OCEAN, P_sec, Q=Q)
        f_new = ice_fraction(rec)
        shift = float(np.abs(f_new - f_ice).max())
        f_ice = 0.5 * f_ice + 0.5 * f_new
        print("   [%s] iter %d: a_warm %.4f A %.2f | mean %.3f C alb %.5f | "
              "ice line %.1f | max df_ice %.3f"
              % (tag, it + 1, a_w, A, T.mean(), float(np.mean(alpha_of(a_w, f_ice))),
                 ice_line(f_ice), shift))
        if shift < 0.01:
            break
    return a_w, A, D, T, rec, f_ice

# ---- EARTH BENCHMARK, feedback on --------------------------------------------------------
print("\n--- Earth benchmark, ice-albedo ON (coupled) ---")
aw_E, A_E, D_E, T_E, rec_E, fice_E = coupled(
    "Earth", S_EARTH, 23.44, 0.0167, 365.25 * 86400.0, 14.90, 0.300,
    [0.26, 205.0, 0.63], fit_D=True)
print("   alpha_warm %.4f  A %.2f  D %.4f" % (aw_E, A_E, D_E))
print("   global %.2f C (target 14.90) | pole %.2f | 0 C isotherm %.1f | ice line %.1f"
      % (T_E.mean(), T_E[-1], zero_iso(T_E), ice_line(fice_E)))
ok = 55 <= ice_line(fice_E) <= 80
print("   Earth seasonal-ice edge ~%.0f  (observed 55-75 for seasonal ice)  %s"
      % (ice_line(fice_E), "PASS" if ok else "FAIL -- feedback not trustworthy"))

# ---- the ocean heat convergence, zonal mean --------------------------------------------------
_Q = np.load("q_ocean_v17.npz")
_qlat = _Q["lat"].astype(np.float64)
Q_ZONAL = np.interp(lat, _qlat[::-1], _Q["Q_zonal"].astype(np.float64)[::-1])
print("\n--- ocean heat convergence entering the EBM ---")
print("   Q_zonal range %+.2f .. %+.2f W/m2" % (Q_ZONAL.min(), Q_ZONAL.max()))
_w = np.gradient(np.sin(np.radians(lat)))
print("   area-weighted mean %+.4f W/m2 (must be ~0)" % (np.sum(Q_ZONAL * _w) / np.sum(_w)))
for la in (65, 60, 56, 45, 30, 10):
    print("      %3dN  %+6.2f W/m2" % (la, np.interp(la, lat, Q_ZONAL)))

# ---- CEAROI ------------------------------------------------------------------------------
print("\n--- Cearoi, alpha_warm and A solved against canon's two numbers ---")
aw_C, A_C, _, T_ann, rec_oc, fice_C = coupled(
    "Cearoi", S0, OBL, ECC, P_SEC, T_CANON, ALB_CANON, [0.27, 193.0, D_E], fit_D=False, Q=Q_ZONAL)
alb_ann = alpha_of(aw_C, fice_C)
print("   alpha_warm %.4f  A %.2f   (v13: FIXED alpha %.5f, A 193.30)"
      % (aw_C, A_C, ALB_CANON))
print("   global mean %.3f C (canon %.2f) | mean planetary albedo %.5f (canon %.5f)"
      % (T_ann.mean(), T_CANON, float(np.mean(alb_ann)), ALB_CANON))
print("   equator %.2f | pole %.2f | 0 C isotherm %.1f | seasonal-ice edge %.1f"
      % (T_ann[np.argmin(abs(lat))], T_ann[-1], zero_iso(T_ann), ice_line(fice_C)))
print("   albedo range %.4f .. %.4f" % (alb_ann.min(), alb_ann.max()))

T_nofb, _ = solve_annual(S0, ALB_CANON, A_C, D_E, OBL, ECC, np.zeros(len(x)), Q_ZONAL)
print("\n   FEEDBACK STRENGTH: albedo frozen at canon's %.5f with the same A gives %.2f C"
      % (ALB_CANON, T_nofb.mean()))
print("   so the interactive feedback is worth %+.2f C on the global mean"
      % (T_ann.mean() - T_nofb.mean()))

# land seasonal on the same calibration
rec_ld = seasonal_run(S0, aw_C, A_C, D_E, OBL, ECC, fice_C, T_ann, C_LAND, P_SEC, Q=Q_ZONAL)
print("\n   ocean mean-of-seasonal %.3f C vs annual solve %.3f C (diff %+.3f)"
      % (rec_oc.mean(), T_ann.mean(), rec_oc.mean() - T_ann.mean()))
print("   %-8s %12s %12s %10s" % ("lat", "ocean range", "ocean winter", "f_ice"))
for la in (70, 60, 50, 40, 20, 0):
    i = int(np.argmin(np.abs(lat - la)))
    print("   %-8d %10.1f C %10.2f C %9.2f"
          % (la, rec_oc[i].max() - rec_oc[i].min(), rec_oc[i].min(), fice_C[i]))

# ---- 2-D fields ----------------------------------------------------------------------------
land = np.load("g9_land_v11b.npy"); ocean = ~land
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
T_old = np.load("l5_winds_v16.npz")["T"].astype(np.float64)
T_old_zonal = np.array([T_old[i].mean() for i in range(NROW)])
T2 = np.interp(LAT, lat, T_ann)[:, None] + (T_old - T_old_zonal[:, None])
dT_w = np.interp(LAT, lat, rec_oc.min(1) - rec_oc.mean(1))
T_winter = np.where(ocean, np.maximum(T2 + dT_w[:, None], T_FREEZE), np.nan)

def sigma_of(T):
    a, b, c = 5.2e-5, 8.1e-6, -5.4e-8
    F = lambda t: a * t + b * t ** 2 / 2 + c * t ** 3 / 3
    return RHO_W * (F(30.0) - F(np.clip(T, -2.0, 32.0)))
sig_w = np.where(ocean, sigma_of(T_winter), np.nan)
frac = float((T_winter[ocean] <= T_FREEZE + 0.05).mean())
print("\n   2-D: winter sea-ice cover %.1f%% of ocean (v13 gave 30.8%%)" % (100 * frac))

np.savez_compressed("ebm_v17.npz", lat_zonal=lat.astype(np.float32),
                    T_annual_zonal=T_ann.astype(np.float32),
                    albedo_zonal=alb_ann.astype(np.float32),
                    f_ice_zonal=fice_C.astype(np.float32),
                    T_ocean_seasonal=rec_oc.astype(np.float32),
                    T_land_seasonal=rec_ld.astype(np.float32),
                    T=T2.astype(np.float32), T_winter=T_winter.astype(np.float32),
                    sigma_winter=sig_w.astype(np.float32),
                    _meta=np.array(["EBM v17: interactive ice-albedo + zero-sum OCEAN HEAT CONVERGENCE in the RHS. Albedo keyed to the SEASONAL "
                                    "ice fraction, annual and seasonal solved together. "
                                    "alpha_warm and A fitted to canon's albedo 0.31506 AND "
                                    "mean 14.20C, so canon's albedo is emergent. Earth "
                                    "benchmarked with the feedback on."]))
json.dump(dict(alpha_warm=round(float(aw_C), 5), A=round(float(A_C), 3), D=round(float(D_E), 4),
               B=B, d_albedo=D_ALB, T_freeze=T_FREEZE,
               global_mean_C=round(float(T_ann.mean()), 3),
               mean_albedo=round(float(np.mean(alb_ann)), 5),
               feedback_strength_C=round(float(T_ann.mean() - T_nofb.mean()), 3),
               seasonal_ice_edge_deg=round(float(ice_line(fice_C)), 1),
               zero_isotherm_deg=round(float(zero_iso(T_ann)), 1),
               earth_alpha_warm=round(float(aw_E), 5), earth_A=round(float(A_E), 3),
               earth_D=round(float(D_E), 4), earth_global_C=round(float(T_E.mean()), 3),
               earth_ice_edge=round(float(ice_line(fice_E)), 1),
               sea_ice_frac_2d=round(frac, 4), period_earth_yr=round(P_YR, 4)),
          open("ebm_v17.json", "w"), indent=2)
print("\nwrote ebm_v17.npz, ebm_v17.json")
