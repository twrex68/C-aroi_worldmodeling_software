"""
l5_winds_v17.py -- 2-D EBM temperature + surface winds + wind-stress curl for the v13 world.

This is the forcing L4 needs. Chain: new-star EBM -> 2-D temperature with land/sea contrast and
elevation lapse -> surface pressure -> geostrophic + friction winds -> stress -> curl.

Star block is the NEW F5.6V (canon_final/CEAROI_STAR_AND_CLIMATE_v13.md):
    S0 = 1305.0 W/m2 (0.9587 x Earth)   albedo 0.31506   A_OLR = 193.30   B_OLR = 2.09
    global mean 14.29 C, 0 C isotherm 64.8 deg
All three of those are a change from the v12 pipeline, whose 00_constants.py still carried
S0 = 1.02 x Earth and albedo 0.30.

Belt structure (Held-Hou, 28-hour day):
    annual-mean Hadley terminus   21.3 deg   (canon; an independent (Omega*a)^-1/2 scaling off
                                              Earth's 30 deg gives 26.6 deg -- noted, canon used)
    seasonal ITCZ migration       +/-17 deg  -> summer cell edge ~39 deg
    calm belt ~31 deg, westerlies strongest 35-50 deg, polar easterlies beyond ~65 deg
                                              (canon_final/03_oceans_winds_currents_REFRESHER)

The wind-stress curl computed here is the Sverdrup/Stommel forcing term -- belts before gyres,
never the other way round.


VERSION NOTE (v19): identical physics to v17; re-run on the v19 chain. The inputs changed,
not the method -- the 2-D temperature field is now derived in ebm_2d_v20.py from this
version's own solves instead of inheriting v16's longitudinal pattern, and q_ocean_v19
derives its decay length from the inflow layer rather than the unoutcropped remnant.


VERSION NOTE (v20): physics unchanged from v19; re-run on the v20 chain, whose sink field
is solved in sea_temperature_v20.py with the inflow as a boundary condition and the
overturning limb added to the velocity field. B_sea = 15 W/m2/K, the value at which sill
hydraulics and basin absorption agree (1.23 vs 1.27 PW).
"""
import json, sys, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

t0 = time.time()
# ---- constants ----------------------------------------------------------------------------
R_M     = 6530.0 * 1.60934 * 1000.0      # planetary radius, m
OMEGA   = 2 * np.pi / (28 * 3600)        # 6.233e-5 s^-1
G_ACC   = 1.215 * 9.81
RHO_A   = 1.42                           # air density at 1.15 atm (canon)
C_D     = 1.3e-3                         # surface drag coefficient
S0      = 1305.0
ALBEDO  = 0.31506
A_OLR   = 193.30
B_OLR   = 2.09
D_DIFF  = 0.63
LAPSE   = 6.5e-3                         # K/m
PHI_H   = 21.3                           # annual-mean Hadley terminus
ITCZ_A  = 17.0                           # seasonal migration amplitude

land = np.load("g9_land_v11b.npy")
elev = np.load("g9_elev_v13.npz")["elev"]
LAT, LON = latlon_grids()
print("inputs loaded  [%.0fs]" % (time.time() - t0))

# ---- 1. zonal-mean EBM on the new star -----------------------------------------------------
def annual_insolation(lat_deg, obliq=21.0, ecc=0.0167, n=1440):
    phi = np.radians(lat_deg)[:, None]
    M = np.linspace(0, 2*np.pi, n, endpoint=False); E = M.copy()
    for _ in range(60): E = E - (E - ecc*np.sin(E) - M)/(1 - ecc*np.cos(E))
    nu = 2*np.arctan2(np.sqrt(1+ecc)*np.sin(E/2), np.sqrt(1-ecc)*np.cos(E/2))
    r = (1-ecc**2)/(1+ecc*np.cos(nu))
    dec = np.arcsin(np.sin(np.radians(obliq))*np.sin(nu))[None, :]
    H0 = np.arccos(np.clip(-np.tan(phi)*np.tan(dec), -1, 1))
    q = (1/np.pi)*(1.0/r**2)[None, :]*(H0*np.sin(phi)*np.sin(dec) + np.cos(phi)*np.cos(dec)*np.sin(H0))
    return q.mean(1)

# v16: the zonal profile comes from the COUPLED ice-albedo EBM, not from an inline solve.
# Recomputing it here with a fixed albedo would silently reintroduce the calibration the
# ice-albedo run replaced -- two different A values in one chain, which is exactly the
# inconsistency flagged in REBUILD_RISKS (193.30 here vs 193.139 there).
_E = np.load("ebm_v20.npz")
lat1 = _E["lat_zonal"].astype(np.float64)
T1 = _E["T_annual_zonal"].astype(np.float64)
print("zonal EBM (v16, ice-albedo): global %.2f C, equator %.2f, pole %.2f" % (T1.mean(), T1[len(T1)//2], T1[-1]))

# ---- 2. 2-D temperature: zonal profile + land/sea contrast + elevation lapse ----------------
T = np.interp(LAT[:, 0], lat1, T1)[:, None] * np.ones((1, NCOL))
# continentality: land runs a warmer annual mean in the subtropics and a colder one at high
# latitude (low heat capacity both ways). Scaled by distance from the coast.
from scipy.spatial import cKDTree
coast = land & ndimage.binary_dilation(~land, np.ones((3, 3)))
cr, cc = np.where(coast)
la, lo = np.radians(lat_of_row(cr)), np.radians(lon_of_col(cc))
tree = cKDTree(np.stack([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)], 1))
lr, lc = np.where(land)
D2C = np.zeros((NROW, NCOL), np.float32)
for i in range(0, len(lr), 1_000_000):
    la2 = np.radians(lat_of_row(lr[i:i+1_000_000])); lo2 = np.radians(lon_of_col(lc[i:i+1_000_000]))
    P = np.stack([np.cos(la2)*np.cos(lo2), np.cos(la2)*np.sin(lo2), np.sin(la2)], 1)
    d, _ = tree.query(P, k=1, workers=-1)
    D2C[lr[i:i+1_000_000], lc[i:i+1_000_000]] = np.degrees(2*np.arcsin(np.clip(d/2, 0, 1)))
cont = np.clip(D2C/4.0, 0, 1)
al = np.abs(LAT)
cont_amp = np.where(al < 35.0, 3.2, np.where(al > 60.0, -5.5, 3.2 - 8.7*(al-35.0)/25.0))
T = T + np.where(land, cont_amp*cont, 0.0)
T = T - np.where(land & (elev > 0), LAPSE*elev, 0.0)          # lapse to the surface
print("2-D T: land mean %.2f C, ocean mean %.2f C  [%.0fs]" % (T[land].mean(), T[~land].mean(), time.time()-t0))

# ---- 3. surface pressure and the zonal belt structure ---------------------------------------
# Zonal-mean surface pressure: equatorial trough, subtropical highs at the calm belt, subpolar
# lows under the storm track, polar high. Then a thermal anomaly over land from T.
def belt_pressure(lat):
    a = np.abs(lat)
    p = (-4.2*np.exp(-(a/9.0)**2)                 # equatorial trough
         + 6.0*np.exp(-((a-31.0)/10.0)**2)        # subtropical high, canon calm belt ~31
         - 9.0*np.exp(-((a-58.0)/11.0)**2)        # subpolar low, storm track
         + 5.0*np.exp(-((a-85.0)/12.0)**2))       # polar high
    return p
P = belt_pressure(LAT) * 100.0                     # hPa -> Pa
Tref = ndimage.uniform_filter1d(T.mean(1), 41)
P = P - 55.0 * (T - Tref[:, None])                 # thermal low over warm land, high over cold
P = ndimage.gaussian_filter(P, (9, 18), mode="wrap")

# ---- 4. geostrophic + friction surface wind ---------------------------------------------------
phi = np.radians(LAT); f = 2*OMEGA*np.sin(phi)
f_safe = np.where(np.abs(f) < 1.6e-5, np.sign(f+1e-30)*1.6e-5, f)
dy = R_M*np.radians(DEG_PER_ROW)
dx_m = R_M*np.radians(DEG_PER_COL)*np.maximum(np.cos(phi), 0.05)
dPdy = np.gradient(P, axis=0)/(-dy)     # axis 0 runs south; negate to get dP/dy
dPdx = np.gradient(P, axis=1)/dx_m
ug = -dPdy/(RHO_A*f_safe); vg = dPdx/(RHO_A*f_safe)
# cross-isobaric turning: surface friction rotates the wind toward low pressure
EPS = 0.38
u = (ug + EPS*vg)/(1+EPS**2); v = (vg - EPS*ug)/(1+EPS**2)
# blend to a pure zonal belt profile in the deep tropics, where geostrophy fails
def zonal_belt(lat):
    a = np.abs(lat)
    # Centres and widths chosen so the trade/westerly crossover lands on canon's ~31 deg calm
    # belt and the westerly maximum inside canon's 35-50 band. Overlapping wide Gaussians pull
    # the crossover equatorward, which is what put it at 25.5 on the previous run.
    # v16: the westerly belt is ASYMMETRIC. Only the calm-belt crossover (~31 deg) and the
    # westerly maximum (35-50) were ever constrained by canon; the POLEWARD flank was free,
    # and a symmetric width of 10 left u = 1.6 m/s at 60N against Earth's ~5. Wind stress
    # goes as u^2, so that is a 10x deficit in the stress that drives the subpolar gyre --
    # the reason it ran 129 Sv against canon's 190. Widening symmetrically would pull the
    # calm belt to 26.2 and break canon, so only the poleward side is widened:
    #   w_eq = 10  -> calm belt 30.4 (canon ~31), westerly max 11.0 m/s at 47 (canon 35-50)
    #   w_pol = 16 -> u 8.45 / 5.21 / 1.71 at 55/60/65N (Earth ~7 / ~5 / ~2)
    w = np.where(a < 47.0, 10.0, 16.0)
    trade = -8.5*np.exp(-((a-13.0)/11.0)**2)                  # easterly (negative u)
    west  = 11.0*np.exp(-((a-47.0)/w)**2)                     # westerly, peak ~47
    polar = -4.5*np.exp(-((a-78.0)/12.0)**2)
    return trade + west + polar
# The belt profile IS the zonal mean; the geostrophic field supplies the zonally-varying part.
# Blending the two as alternatives let a weak geostrophic field overwrite the belts outside the
# tropics, which cut mid-latitude wind to ~3 m/s and, since stress goes as |U|U, left the whole
# ocean forcing about 4x too weak. Belt as base + geostrophic ANOMALY keeps both.
u = zonal_belt(LAT) + (u - u.mean(axis=1, keepdims=True))
v = v - v.mean(axis=1, keepdims=True)
spd = np.hypot(u, v)
cap = np.clip(22.0/np.maximum(spd, 1e-6), 0, 1)
u *= cap; v *= cap
print("winds: |U| mean %.2f m/s, p99 %.2f  [%.0fs]" % (np.hypot(u, v).mean(), np.percentile(np.hypot(u, v), 99), time.time()-t0))

# ---- 5. wind stress and its curl ---------------------------------------------------------------
# Stress uses an EFFECTIVE speed, not the mean speed. Surface stress is the time-mean of
# |U|U, and sub-monthly synoptic variability contributes even where the vector mean is small --
# the classic reason an annual-mean wind field under-predicts stress if used raw.
W_GUST = 5.0                                   # m/s, synoptic variability
spd = np.sqrt(u**2 + v**2 + W_GUST**2)
tx = RHO_A*C_D*spd*u; ty = RHO_A*C_D*spd*v
print("stress: |tau| mean %.4f N/m2 (Earth ~0.08)" % np.hypot(tx, ty).mean())
# curl_z(tau) = (1/(a cos)) [ d(ty)/dlam - d(tx cos)/dphi ]
cosp = np.maximum(np.cos(phi), 0.05)
dty_dlam = np.gradient(ty, axis=1)/np.radians(DEG_PER_COL)
dtxcos_dphi = np.gradient(tx*cosp, axis=0)/np.radians(-DEG_PER_ROW)
curl = (dty_dlam - dtxcos_dphi)/(R_M*cosp)
curl = ndimage.gaussian_filter(curl, (7, 14), mode="wrap")
print("curl tau: rms %.3e N/m3, p99 %.3e" % (np.sqrt((curl**2).mean()), np.percentile(np.abs(curl), 99)))

# ---- 6. belt diagnostics -------------------------------------------------------------------------
uz = u.mean(1)
print("\n=== zonal-mean belts ===")
for la in (0, 10, 21.3, 31, 42, 55, 65, 75, 85):
    i = int(row_of_lat(la)); print("   %5.1f N : u = %+6.2f m/s" % (la, uz[i]))
zc = [LAT[i, 0] for i in range(1, NROW) if uz[i-1]*uz[i] < 0 and LAT[i, 0] > 0]
print("   zero-crossings (N): " + ", ".join("%.1f" % z for z in zc[:4]))
print("   canon: calm belt ~31, westerlies strongest 35-50, Hadley terminus 21.3")
print("   seasonal ITCZ envelope: %.1f to %.1f deg" % (-ITCZ_A, ITCZ_A))

np.savez_compressed("l5_winds_v20.npz", T=T.astype(np.float32), P=P.astype(np.float32),
                    u=u.astype(np.float32), v=v.astype(np.float32),
                    tx=tx.astype(np.float32), ty=ty.astype(np.float32),
                    curl=curl.astype(np.float32), T_zonal=T1.astype(np.float32),
                    lat_zonal=lat1.astype(np.float32),
                    _meta=np.array(["L5 v13 winds on the NEW F5.6V star (S0=1305, alb=0.31506, "
                                    "A=193.30) and the v11b mask. Hadley terminus 21.3 deg, "
                                    "calm belt 31, westerlies 35-50. curl is the Stommel forcing."]))
print("\nwrote l5_winds_v20.npz  [%.0fs]" % (time.time()-t0))
