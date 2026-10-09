"""
ebm_seasonal_v13.py -- seasonal EBM for Cearoi, to get the WINTER ocean surface field.

WHY THIS EXISTS. Deep convection is a threshold process that happens in a few weeks of
intense winter surface cooling. Every field in the v13 chain so far is annual-mean, which
systematically understates it: an annual-mean buoyancy loss can sit below a threshold that
the actual winter crosses every year. Author ruling 2026-09-14: build the winter field.

    C(x) dT/dt = S(x,t)(1-alpha) - (A + B T) + D d/dx[(1-x^2) dT/dx]

Same A, B, D as the annual v13 EBM (ebm_v13.py) so the annual mean of this run reproduces
that one -- which is checked explicitly below, and is the whole reason to reuse them rather
than retune.

TWO HEAT CAPACITIES. Ocean and land are run separately because their thermal inertia
differs by more than an order of magnitude, and the difference IS the seasonal cycle:

    ocean   C = rho cp h_mix, h_mix = 75 m   ->  tau = C/B ~ 4.7 Cearoi years
    land    C = 2.0e7 J/m^2/K (a few metres of rock)  ->  tau ~ 0.13 Cearoi years

The ocean's long timescale is why its seasonal swing is modest -- and that is not a
disappointment to be tuned away, it is the reason winter convection is hard and why the
Sill's geometry has to do the work canon asks of it.

CEAROI'S YEAR IS LONGER THAN EARTH'S. a = 1.52 AU around a 1.220 Msol star gives
P = sqrt(a^3/M) = 1.697 Earth years = 620 Earth days. Winter has ~70% longer to bite than
Earth's does, which partly offsets the lower obliquity (21 deg vs 23.44). Both effects are
carried exactly rather than assumed to cancel.

SALINITY IS ABSENT -- stated, not hidden. Real deep-water formation is as much a salinity
story as a temperature one: the North Atlantic sinks partly because it is salty, and the
North Pacific does not sink partly because it is fresh. v13 has no salinity field (L6
precipitation has not been re-run), so density here is temperature-only. This matters for
ranking candidate basins, and it is flagged again where that ranking is done.
"""
import json, sys
import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

SIG, S_EARTH = 5.670374419e-8, 1361.2
NROW, NCOL = 2625, 5250
T_FREEZE = -1.9

# --- Cearoi orbital / stellar block (canon, updated 2026-09-14) -----------------------
L_STAR, A_AU, M_STAR = 2.215, 1.52, 1.220
OBL, ECC, ALB = 21.0, 0.0167, 0.31506
S0 = S_EARTH * L_STAR / A_AU**2
P_YR = np.sqrt(A_AU**3 / M_STAR)                 # Kepler, in Earth years
P_SEC = P_YR * 365.25 * 86400.0
print("=" * 78)
print("CEAROI SEASONAL EBM -- winter ocean surface field")
print("=" * 78)
print("orbital period %.3f Earth years (%.0f Earth days); obliquity %.1f deg; S0 %.1f W/m2"
      % (P_YR, P_YR * 365.25, OBL, S0))

# --- EBM coefficients, taken from the annual v13 run ---------------------------------
from scipy.optimize import fmin
lat = np.degrees(np.arcsin(np.linspace(-1, 1, 181)))
x = np.sin(np.radians(lat))
B = 2.09

def insol_series(lat_deg, obliq, ecc, n=360):
    """Daily-mean insolation q(lat, t) over one orbit, normalised to S0=1 at TOA."""
    phi = np.radians(lat_deg)[:, None]
    M = np.linspace(0, 2 * np.pi, n, endpoint=False)
    E = M.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc**2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(np.sin(np.radians(obliq)) * np.sin(nu))[None, :]
    H0 = np.arccos(np.clip(-np.tan(phi) * np.tan(dec), -1, 1))
    return (1 / np.pi) * (1.0 / r**2)[None, :] * (H0 * np.sin(phi) * np.sin(dec)
                                                  + np.cos(phi) * np.cos(dec) * np.sin(H0))

# recover A and D exactly as ebm_v13.py did (Earth benchmark, then applied to Cearoi)
def solve_annual(S0_, alb, A, D, obl, ecc):
    S = S0_ * insol_series(lat, obl, ecc).mean(1)
    n = len(x); Mm = np.zeros((n, n)); rhs = S * (1 - alb) - A
    dx = x[1] - x[0]
    for i in range(n):
        Mm[i, i] += B
        if 0 < i < n - 1:
            cp = D * (1 - ((x[i] + x[i+1]) / 2)**2) / dx**2
            cm = D * (1 - ((x[i] + x[i-1]) / 2)**2) / dx**2
            Mm[i, i] += cp + cm; Mm[i, i+1] -= cp; Mm[i, i-1] -= cm
    for i in (0, n - 1):
        j = 1 if i == 0 else n - 2
        c = D * (1 - ((x[i] + x[j]) / 2)**2) / dx**2
        Mm[i, i] += c; Mm[i, j] -= c
    return np.linalg.solve(Mm, rhs)

def earth_err(p):
    T = solve_annual(S_EARTH, 0.30, p[0], p[1], 23.44, 0.0167)
    return (T.mean() - 14.90)**2 + (T[-1] + 3.34)**2 + (T[np.argmin(abs(lat))] - 24.09)**2
A_E, D_E = fmin(earth_err, [205.5, 0.630], disp=False)
print("Earth-benchmarked coefficients: A=%.2f  D=%.4f  B=%.2f" % (A_E, D_E, B))

# Cearoi's A is offset so the annual global mean hits canon's 14.20 C (as v13 did)
def cearoi_err(A):
    return (solve_annual(S0, ALB, float(np.asarray(A).ravel()[0]), D_E, OBL, ECC).mean() - 14.20)**2
A_C = float(fmin(cearoi_err, [A_E], disp=False)[0])
T_ann_zonal = solve_annual(S0, ALB, A_C, D_E, OBL, ECC)
print("Cearoi A=%.2f -> annual global mean %.2f C (canon 14.20)" % (A_C, T_ann_zonal.mean()))

# --- seasonal integration -------------------------------------------------------------
RHO_W, CP_W, H_MIX = 1027.0, 3990.0, 75.0
C_OCEAN = RHO_W * CP_W * H_MIX
C_LAND  = 2.0e7
print("\nheat capacities: ocean %.2e J/m2/K (tau %.2f yr), land %.2e (tau %.2f yr)"
      % (C_OCEAN, C_OCEAN / B / P_SEC, C_LAND, C_LAND / B / P_SEC))

NT = 720
S_t = S0 * insol_series(lat, OBL, ECC, NT)          # (nlat, NT)
dt = P_SEC / NT
dx = x[1] - x[0]

# IMPLICIT (backward Euler) stepping. The first attempt used explicit stepping and blew up:
# stability needs dt < C dx^2 / (2 D), which for land (C = 2e7) is ~1,600 s against the
# 74,400 s output step -- a factor of 45 over. Rather than sub-step 45x, step implicitly,
# which is unconditionally stable and costs one pre-factorised solve per step.
from scipy.linalg import lu_factor, lu_solve

def _diffusion_matrix(n):
    Lm = np.zeros((n, n))
    for i in range(n):
        if 0 < i < n - 1:
            cp = D_E * (1 - ((x[i] + x[i+1]) / 2)**2) / dx**2
            cm = D_E * (1 - ((x[i] + x[i-1]) / 2)**2) / dx**2
            Lm[i, i] += cp + cm; Lm[i, i+1] -= cp; Lm[i, i-1] -= cm
    for i in (0, n - 1):
        j = 1 if i == 0 else n - 2
        c = D_E * (1 - ((x[i] + x[j]) / 2)**2) / dx**2
        Lm[i, i] += c; Lm[i, j] -= c
    return Lm

def run_seasonal(C, n_orbits=40):
    n = len(x)
    Lm = _diffusion_matrix(n)
    Amat = np.eye(n) + (dt / C) * (B * np.eye(n) + Lm)
    lu = lu_factor(Amat)
    T = T_ann_zonal.copy()
    rec = np.zeros((n, NT))
    for orbit in range(n_orbits):
        for k in range(NT):
            b = T + (dt / C) * (S_t[:, k] * (1 - ALB) - A_C)
            T = lu_solve(lu, b)
            if orbit == n_orbits - 1:
                rec[:, k] = T
    return rec

print("integrating %d orbits x %d steps for ocean and land ..." % (40, NT))
rec_oc = run_seasonal(C_OCEAN)
rec_ld = run_seasonal(C_LAND)

T_oc_mean = rec_oc.mean(1); T_oc_min = rec_oc.min(1); T_oc_max = rec_oc.max(1)
T_ld_mean = rec_ld.mean(1); T_ld_min = rec_ld.min(1); T_ld_max = rec_ld.max(1)

print("\nCHECK: seasonal annual mean vs the annual solve (they must agree)")
print("   ocean  mean-of-seasonal %.2f C   annual solve %.2f C   diff %+.3f"
      % (T_oc_mean.mean(), T_ann_zonal.mean(), T_oc_mean.mean() - T_ann_zonal.mean()))
if abs(T_oc_mean.mean() - T_ann_zonal.mean()) > 0.35:
    print("   WARNING: drift too large -- the seasonal run has not equilibrated.")

print("\nseasonal amplitude (max-min), by latitude:")
for la in (70, 60, 50, 40, 20, 0):
    i = np.argmin(np.abs(lat - la))
    print("   %3d N   ocean %5.1f C (winter %6.2f)   land %5.1f C (winter %6.2f)"
          % (la, T_oc_max[i] - T_oc_min[i], T_oc_min[i],
             T_ld_max[i] - T_ld_min[i], T_ld_min[i]))

# --- build the 2-D winter ocean field -------------------------------------------------
# The 2-D annual field already carries the zonal structure the full model produced; the
# seasonal run supplies the OCEAN winter departure from the zonal annual mean. Adding the
# departure preserves the 2-D structure instead of overwriting it with a zonal profile.
land = np.load("g9_land_v11b.npy")
ocean = ~land
T2 = np.load("l5_winds_v13.npz")["T"].astype(np.float64)
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)

dT_winter = np.interp(LAT, lat, T_oc_min - T_oc_mean)       # negative
T_winter = np.where(ocean, np.maximum(T2 + dT_winter[:, None], T_FREEZE), np.nan)
T_annual_oc = np.where(ocean, np.maximum(T2, T_FREEZE), np.nan)

def alpha_sw(T):
    T = np.clip(T, -2.0, 32.0)
    return 5.2e-5 + 8.1e-6 * T - 5.4e-8 * T**2

# Surface density anomaly relative to the warmest water (temperature-only; no salinity).
#
# alpha is strongly temperature-dependent, so density must INTEGRATE it over the range:
#     sigma(T) = rho_ref * \int_T^{T_ref} alpha(T') dT'
# The first version used alpha(T) * (T_ref - T) with alpha evaluated at the local T, which
# made near-freezing water come out LESS dense than annual-mean water -- 1.19 vs 1.44 kg/m3
# at 60-75N. That is not merely imprecise, it inverts the sign of the thing this whole step
# is trying to detect. Colder water must always be denser.
#
# The physics that survives the fix, and matters for the basin ranking: alpha falls from
# 2.2e-4 /K at 25 C to 5.2e-5 /K at 0 C, so the LAST few degrees of cooling buy very little
# density. That is precisely why Earth's polar deep-water formation is driven by salinity
# (brine rejection under forming sea ice), not by temperature -- and v13 has no salinity
# field. Flagged again at the ranking step.
T_REF = 30.0
def sigma_of(T):
    a, b, c = 5.2e-5, 8.1e-6, -5.4e-8
    F = lambda t: a * t + b * t**2 / 2 + c * t**3 / 3
    return RHO_W * (F(T_REF) - F(np.clip(T, -2.0, 32.0)))
sigma_winter = np.where(ocean, sigma_of(T_winter), np.nan)
sigma_annual = np.where(ocean, sigma_of(T_annual_oc), np.nan)

print("\n2-D winter ocean field:")
for la0, la1 in ((60, 75), (50, 60), (40, 50)):
    m = ocean & (LAT[:, None] >= la0) & (LAT[:, None] < la1)
    print("   %2d-%2d N  winter SST mean %6.2f C (annual %6.2f)  sigma %6.2f (annual %6.2f) kg/m3"
          % (la0, la1, np.nanmean(T_winter[m]), np.nanmean(T_annual_oc[m]),
             np.nanmean(sigma_winter[m]), np.nanmean(sigma_annual[m])))
frac = float((T_winter[ocean] <= T_FREEZE + 0.05).mean())
print("   %.1f%% of ocean reaches the freezing point in winter (sea-ice cover)" % (100 * frac))

np.savez_compressed("ebm_seasonal_v13.npz",
                    lat_zonal=lat.astype(np.float32),
                    T_ocean_seasonal=rec_oc.astype(np.float32),
                    T_land_seasonal=rec_ld.astype(np.float32),
                    T_winter=T_winter.astype(np.float32),
                    sigma_winter=sigma_winter.astype(np.float32),
                    sigma_annual=sigma_annual.astype(np.float32),
                    _meta=np.array(["Cearoi seasonal EBM. Period %.3f Earth yr from Kepler "
                                    "(a=1.52 AU, M=1.220 Msol). Ocean C from a %.0f m mixed "
                                    "layer, land C=2e7. Winter 2-D field = annual 2-D field "
                                    "plus the zonal ocean winter departure. Density is "
                                    "TEMPERATURE-ONLY -- no salinity field exists in v13."
                                    % (P_YR, H_MIX)]))
json.dump(dict(period_earth_yr=round(P_YR, 4), A_cearoi=round(A_C, 3), A_earth=round(float(A_E), 3),
               D=round(float(D_E), 4), C_ocean=C_OCEAN, C_land=C_LAND, h_mix_m=H_MIX,
               ocean_amp_60N=round(float(T_oc_max[np.argmin(abs(lat-60))]
                                        - T_oc_min[np.argmin(abs(lat-60))]), 2),
               winter_sst_60_75N=round(float(np.nanmean(
                   T_winter[ocean & (LAT[:, None] >= 60) & (LAT[:, None] < 75)])), 2),
               sea_ice_frac=round(frac, 4)),
          open("ebm_seasonal_v13.json", "w"), indent=2)
print("\nwrote ebm_seasonal_v13.npz, ebm_seasonal_v13.json")
