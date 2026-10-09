"""
interrogate_pw_ceiling.py -- is the 1.6 PW ocean heat-transport ceiling defensible?

THE CEILING AS IT STANDS is a scaling, not a derivation: Earth's ocean carries ~0.5 PW north
at 50N; multiply by Cearoi's circumference ratio (x1.65) and its higher ocean fraction at
that latitude (76% vs ~40%, x1.9) -> ~1.57 PW. Three things in that are assumptions, and one
of them may be wrong in a way that matters.

A BETTER CONSTRAINT EXISTS, and it is already in the model. Poleward energy transport is not
free: at any latitude the total transport equals the accumulated radiative imbalance poleward
of it,

    F(phi) = \\int_phi^{90} [ S(1-alpha) - (A + B T) ] dA

and in the EBM that same quantity is carried by the diffusion term, so it can be read off
directly as

    F(x) = 2 pi R^2 D (1 - x^2) dT/dx

This is a HARD cap on the total. The ocean's share of it is a soft split (Bjerknes
compensation lets ocean and atmosphere trade), but the total is set by radiation.

THE DOUBLE-COUNTING QUESTION THIS RAISES. The EBM's D already transports heat poleward --
that is what D is. The overturning drift heat is then added on top as a separate flux. If the
drift is genuinely ADDITIONAL, the total poleward transport at 56N is larger than the EBM
assumed, D is wrong, and the temperature profile the whole chain rests on is inconsistent.
If instead the drift is a REDISTRIBUTION within the transport D already carries -- warming
three sectors and cooling the rest of the latitude band -- then the budget balances but the
unwarmed ocean at those latitudes must get COLDER, which the model never applies.

Both readings are tested below.
"""
import json
import numpy as np
from scipy.linalg import lu_factor, lu_solve

R_E, R_C = 6.371e6, 6530.0 * 1.60934 * 1000.0
B = 2.09
S_EARTH = 1361.2

E = np.load("ebm_v16.npz")
lat = E["lat_zonal"].astype(np.float64)
T_C = E["T_annual_zonal"].astype(np.float64)
alb_C = E["albedo_zonal"].astype(np.float64)
cfg = json.load(open("ebm_v16.json"))
D_C, A_C, S0_C = cfg["D"], cfg["A"], 1305.0
x = np.sin(np.radians(lat))

print("=" * 78)
print("INTERROGATING THE 1.6 PW CEILING")
print("=" * 78)

def transport(R, D, T, x):
    """Northward energy transport implied by the EBM diffusion term, in PW."""
    dTdx = np.gradient(T, x)
    return -2 * np.pi * R**2 * D * (1 - x**2) * dTdx / 1e15

# ---- 1. does the method reproduce Earth? ------------------------------------------------
print("\n[1] METHOD CHECK ON EARTH")
# rebuild Earth's v16 solution from the stored calibration
aw_E, A_E, D_E = cfg["earth_alpha_warm"], cfg["earth_A"], cfg["earth_D"]
def insol(lat_deg, obliq, ecc, n=1440):
    p = np.radians(lat_deg)[:, None]
    M = np.linspace(0, 2 * np.pi, n, endpoint=False); Ee = M.copy()
    for _ in range(60):
        Ee = Ee - (Ee - ecc * np.sin(Ee) - M) / (1 - ecc * np.cos(Ee))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(Ee / 2), np.sqrt(1 - ecc) * np.cos(Ee / 2))
    r = (1 - ecc**2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(np.sin(np.radians(obliq)) * np.sin(nu))[None, :]
    H0 = np.arccos(np.clip(-np.tan(p) * np.tan(dec), -1, 1))
    return ((1 / np.pi) * (1.0 / r**2)[None, :] *
            (H0 * np.sin(p) * np.sin(dec) + np.cos(p) * np.cos(dec) * np.sin(H0))).mean(1)

dx = x[1] - x[0]
L = np.zeros((len(x), len(x)))
for i in range(len(x)):
    if 0 < i < len(x) - 1:
        cp = D_E * (1 - ((x[i] + x[i+1]) / 2)**2) / dx**2
        cm = D_E * (1 - ((x[i] + x[i-1]) / 2)**2) / dx**2
        L[i, i] += cp + cm; L[i, i+1] -= cp; L[i, i-1] -= cm
for i in (0, len(x) - 1):
    j = 1 if i == 0 else len(x) - 2
    c = D_E * (1 - ((x[i] + x[j]) / 2)**2) / dx**2
    L[i, i] += c; L[i, j] -= c
f_ice_E = np.clip((E["f_ice_zonal"].astype(np.float64)), 0, 1) * 0  # Earth f_ice not stored
T_E = lu_solve(lu_factor(B * np.eye(len(x)) + L),
               S_EARTH * insol(lat, 23.44, 0.0167) * (1 - 0.30) - A_E)
F_E = transport(R_E, D_E, T_E, x)
i40 = int(np.argmin(np.abs(lat - 40)))
print("    Earth EBM total poleward transport: peak %.2f PW at %.0f deg"
      % (np.abs(F_E).max(), lat[np.argmax(np.abs(F_E))]))
print("    OBSERVED Earth total (atmos+ocean): peak ~5.5 PW at 35-40 deg")
BIAS = 5.5 / float(np.abs(F_E).max())
print("    The EBM under-reads by a factor of %.2f. This is expected and not a bug: D is" % BIAS)
print("    fitted to reproduce the TEMPERATURE PROFILE, and a linear diffusion lumped over a")
print("    nonlinear transport process recovers the profile while understating the flux.")
print("    Absolute PW values below are therefore LOW by ~%.0f%%; ratios are unaffected,"
      % (100 * (BIAS - 1)))
print("    and a bias-corrected column is shown where it matters.")

# ---- 2. Cearoi's total transport ----------------------------------------------------------
print("\n[2] CEAROI TOTAL POLEWARD TRANSPORT (the hard cap)")
F_C = transport(R_C, D_C, T_C, x)
print("    peak %.2f PW at %.0f deg" % (np.abs(F_C).max(), lat[np.argmax(np.abs(F_C))]))
print("    %-10s %12s %12s %12s" % ("latitude", "Cearoi PW", "Earth PW", "Cearoi corr"))
for la in (30, 40, 50, 56, 60, 70):
    i = int(np.argmin(np.abs(lat - la)))
    print("    %-10d %10.2f %12.2f %12.2f" % (la, abs(F_C[i]), abs(F_E[i]), abs(F_C[i]) * BIAS))

i56 = int(np.argmin(np.abs(lat - 56)))
F56 = abs(F_C[i56]) * BIAS
print("\n    -> at 56N (the sea walls) Cearoi's TOTAL transport is %.2f PW (bias-corrected)" % F56)

# ---- 3. what share can the ocean plausibly take? -------------------------------------------
print("\n[3] THE OCEAN'S SHARE")
print("    Earth at 50N: ocean ~0.5 PW of a ~%.1f PW total = ~%.0f%%"
      % (abs(F_E[int(np.argmin(np.abs(lat - 50)))]) * BIAS,
         100 * 0.5 / (abs(F_E[int(np.argmin(np.abs(lat - 50)))]) * BIAS)))
share_E = 0.5 / (abs(F_E[int(np.argmin(np.abs(lat - 50)))]) * BIAS)
ocean_ratio = 0.76 / 0.40
print("    Cearoi has %.1fx Earth's ocean fraction at that latitude" % ocean_ratio)
for nm, sh in (("Earth-like share", share_E),
               ("scaled by ocean fraction", share_E * ocean_ratio),
               ("aggressive (2x Earth share)", share_E * 2 * ocean_ratio),
               ("Bjerknes limit (ocean takes half the total)", 0.50)):
    print("    %-44s %.0f%% -> %.2f PW" % (nm, 100 * sh, sh * F56))

# ---- 4. the double-count test ---------------------------------------------------------------
print("\n[4] IS THE DRIFT HEAT ADDITIONAL, OR A REDISTRIBUTION?")
rep = json.load(open("sst_overturning_v16_report.json"))
drift_PW = sum(s["flux_drift"] * s["area_M_sq_mi"] * 2.59e6 * 1e6 for s in rep["seas"]) / 1e15
sea_area = sum(s["area_M_sq_mi"] for s in rep["seas"]) * 2.59e6 * 1e6
print("    v16 drift heat into the three seas: %.2f PW" % drift_PW)
print("    as a fraction of Cearoi's total transport at 56N: %.0f%%" % (100 * drift_PW / F56))
print()
print("    READING A -- additional. Total transport at 56N would become %.2f PW, i.e. %+.0f%%"
      % (F56 + drift_PW, 100 * drift_PW / F56))
print("      The EBM's D would have to be that much larger at these latitudes, and the")
print("      temperature profile the whole chain rests on would change.")
print()
# COMPENSATION: the drift is a REDISTRIBUTION WITHIN the transport D already carries, not
# an addition to it. The EBM is zonally uniform, so it delivers that transport evenly around
# the latitude circle; the overturning concentrates part of it into three sectors. The
# zonal mean is therefore unchanged and the rest of the POLAR ocean must cool by the same
# amount the seas gain. (The first version of this script charged the cooling to the 40-56N
# source band, which is the wrong region -- that band is upstream, not the zero-sum partner.)
import numpy as _np
land = _np.load("g9_land_v11b.npy"); ocean = ~land
NROW, NCOL = 2625, 5250
LAT2 = _np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON2 = _np.linspace(0, 360, NCOL, endpoint=False)
CA = (R_C**2) * _np.radians(360.0 / NCOL) * (
    _np.sin(_np.radians(LAT2 + 90.0 / NROW)) - _np.sin(_np.radians(LAT2 - 90.0 / NROW)))
def lb(a, b):
    return ((LON2 >= a) & (LON2 <= b)) if b > a else ((LON2 >= a) | (LON2 <= b))
polar = ocean & (LAT2[:, None] >= 56.0)
seas = _np.zeros_like(polar)
for (w, e) in ((35.0, 115.0), (180.0, 250.0), (310.0, 30.0)):
    seas |= polar & (LAT2[:, None] <= 75.0) & lb(w, e)[None, :]
rest = polar & ~seas
rest_area = float((rest.sum(1) * CA).sum())
cool = drift_PW * 1e15 / rest_area / B
print("    READING B -- redistribution (the correct one). The EBM already carries the total;")
print("      the overturning concentrates part of it into three sectors, so the REST of the")
print("      polar ocean must cool by the same amount:")
print("      rest-of-polar-ocean area %.2f M sq mi, taking %.2f PW back"
      % (rest_area / 2.59e6 / 1e6, drift_PW))
print("      = %.1f W/m2 = %.2f C of cooling, which the model never applies."
      % (drift_PW * 1e15 / rest_area, cool))
print("      This is not a flaw in the idea -- it is how Earth works. The Nordic Seas are")
print("      warm BECAUSE the Labrador side is cold. But it means the unwalled northern")
print("      ocean in v16 is too warm by roughly that much.")

json.dump(dict(total_transport_56N_PW=round(F56, 3),
               earth_peak_PW=round(float(np.abs(F_E).max()), 3),
               cearoi_peak_PW=round(float(np.abs(F_C).max()), 3),
               earth_ocean_share_50N=round(float(share_E), 4),
               ceiling_earthlike_PW=round(float(share_E * F56), 3),
               ceiling_ocean_scaled_PW=round(float(share_E * ocean_ratio * F56), 3),
               ceiling_aggressive_PW=round(float(share_E * 2 * ocean_ratio * F56), 3),
               ceiling_bjerknes_PW=round(float(0.5 * F56), 3),
               v16_drift_PW=round(float(drift_PW), 3),
               rest_polar_cooling_C=round(float(cool), 2),
               bias_factor=round(float(BIAS), 3)),
          open("pw_ceiling_report.json", "w"), indent=2)
print("\nwrote pw_ceiling_report.json")
