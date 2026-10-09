"""
l4_thermocline_v13.py -- 1.5-layer reduced-gravity thermocline on the v13 ocean.

Luyten-Pedlosky-Stommel: an active warm layer of variable thickness h(x,y) over a
motionless abyss, with the barotropic transport psi concentrated in that layer.

        h^2(x,y) = h0^2 + 2 f(phi) psi(x,y) / g'(phi)

Anticyclonic gyre -> f*psi > 0 -> thicker warm layer (Ekman convergence, downwelling).
Cyclonic gyre     -> f*psi < 0 -> thinner warm layer (Ekman divergence, upwelling).

WHAT IS DIFFERENT FROM v12 (both are author rulings, 2026-09-14):

  h0 = 318 m, DERIVED (thermo_constants_v13.py) from Cearoi's own Ekman pumping,
       basin width, beta and stratification -- not v12's inherited Earth 350 m.
       The same scaling reproduces 357 m for Earth, against an observed 300-500 m.

  g' = g'(phi), LATITUDE-VARYING, from the v13 EBM SST with a temperature-dependent
       seawater expansion coefficient, floored at the Arctic-halocline value.
       v12 used one tropical constant everywhere.

  g' SITS IN A DENOMINATOR, so a soft high-latitude thermocline amplifies the gyre
  signal. That is exactly where the four Norway/Scotland coasts are tested, so the
  floor is load-bearing and is reported rather than buried: poleward of |lat| 40.7
  the floor is what sets g', which means that across all four test coasts the
  "latitude-varying" treatment is in practice a constant. It is the RIGHT constant
  -- polar stratification really is haline, not thermal -- but it is a constant, and
  the result must not be read as if the EBM were shaping g' at those latitudes.

SIGN DISCIPLINE. Row index runs SOUTHWARD (row 0 = +90), so np.gradient(.., axis=0)
returns -d/dy. The v13 wind step lost a whole afternoon to exactly this sign,
putting easterlies where canon has the strongest westerlies. Every latitude
derivative here is written with an explicit -dy.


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

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

t0 = time.time()
R_M    = 6530.0 * 1.60934 * 1000.0
OMEGA  = 2 * np.pi / (28 * 3600)
RHO_A  = 1.42            # Cearoi surface air density (canon)
CD_OCE = 1.3e-3
EKMAN_FRAC = 0.025       # surface Ekman drift as a fraction of wind speed
H_MIN, H_MAX = 100.0, 1500.0
COS_SAFE = 5e-3
NROW, NCOL = 2625, 5250

print("=" * 78)
print("v13 1.5-LAYER THERMOCLINE")
print("=" * 78)

C = np.load("thermo_constants_v20.npz")
H0 = json.load(open("thermo_constants_v20.json"))["H0_m"]
g_prime = C["g_prime"].astype(np.float64)
land = np.load("g9_land_v11b.npy")
ocean = ~land
import os
SRC = os.environ.get("L4SRC", "l4_ocean_v13.npz")
TAG = os.environ.get("TAG", "")
print("psi source:", SRC)
L4 = np.load(SRC)
psi = L4["psi_full"].astype(np.float64)
W = np.load("l5_winds_v20.npz")
tx, ty = W["tx"].astype(np.float64), W["ty"].astype(np.float64)

LAT  = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
phi  = np.radians(LAT)
cosp = np.cos(phi)
f    = 2 * OMEGA * np.sin(phi)
DPHI = np.radians(180.0 / NROW)
DLAM = np.radians(360.0 / NCOL)
safe = np.abs(cosp) > COS_SAFE

print("h0 = %.0f m (derived), g' = %.5f..%.5f m/s^2 (latitude-varying)"
      % (H0, g_prime.min(), g_prime.max()))
print("psi peak %.0f Sv" % (np.abs(psi).max() / 1e6))

# ---- thermocline depth --------------------------------------------------------------
h_sq = H0**2 + 2.0 * (f / g_prime)[:, None] * psi

# ---- OUTCROP, not "clipping" ---------------------------------------------------------
# Where a cyclonic gyre drives h^2 below zero the warm layer has not become thin -- it has
# SURFACED. LPS is a ventilated SUBTROPICAL thermocline theory; in cyclonic gyres it runs
# past its own domain of validity, and the h^2 <= 0 contour is the physically meaningful
# thing it produces there: the outcrop line, the subpolar front where the warm layer meets
# the atmosphere directly.
#
# v12 reported 0.6% of cells at the low clip and treated it as tail-cleaning. On the v13
# psi field it is 26%, and an A/B run confirms this is NOT caused by the new derived
# constants -- v12's own h0=350 / g'=const give 23.2% on this same psi. It is the v13
# geography and wind field. And it lands where it should: 94% of the 45-60S band (the
# Austral circumpolar band, where Earth's thermocline outcrops too) and 60% of 45-60N.
#
# In an outcrop cell the flow is NOT a concentrated warm-layer jet, so dividing the
# transport by a fictitious 100 m layer manufactures a fast surface current out of nothing.
# With no stratified layer to concentrate it, the flow is barotropic: the transport is
# spread over the whole water column. That is what is done here.
outcrop = ocean & (h_sq <= 0.0)
n_out = int(outcrop.sum())
n_hi = int(((h_sq > H_MAX**2) & ocean).sum())
h = np.where(ocean, np.sqrt(np.clip(h_sq, H_MIN**2, H_MAX**2)), 0.0)
h = np.where(outcrop, 0.0, h)            # h=0 marks "no warm layer here"

H_col = np.clip(-np.load("g9_bathy_v15.npy"), H_MIN, 6000.0)   # water-column depth
h_eff = np.where(outcrop, H_col, h)      # barotropic where outcropped, layer where not

ho = h[ocean & ~outcrop]
print("\nh(x,y) where a warm layer exists: p10 %.0f  median %.0f  p90 %.0f  max %.0f m"
      % (np.percentile(ho, 10), np.median(ho), np.percentile(ho, 90), ho.max()))
print("   OUTCROP (warm layer at the surface): %.1f%% of ocean; %.2f%% at h_max"
      % (100.0 * n_out / ocean.sum(), 100.0 * n_hi / ocean.sum()))
for lo, hi in ((60, 90), (45, 60), (30, 45), (-45, 45), (-60, -45), (-90, -60)):
    m = (LAT > lo) & (LAT <= hi)
    tot = ocean[m].sum()
    if tot:
        print("      lat %4d..%4d  %5.1f%% outcropped" % (lo, hi, 100.0 * outcrop[m].sum() / tot))

# ---- surface velocity: geostrophic transport concentrated in the layer, + Ekman ------
u_int = np.zeros_like(psi)
v_int = np.zeros_like(psi)
dy = R_M * DPHI
u_int[1:-1] = -(psi[2:] - psi[:-2]) / (2.0 * (-dy))        # row runs south: -dy
dx = (R_M * cosp * DLAM)[:, None]
v_int = np.where(safe[:, None], (np.roll(psi, -1, 1) - np.roll(psi, 1, 1)) / (2.0 * dx), 0.0)

h_safe = np.where(h_eff > 0, h_eff, 1.0)
u_geo = np.where(ocean, u_int / h_safe, 0.0)
v_geo = np.where(ocean, v_int / h_safe, 0.0)

# ---- Ekman: TWO different velocities, and v12 conflated them -------------------------
# "2.5% of the wind speed, deflected 45 deg" is the SKIN DRIFT -- the velocity of the top
# few metres, the thing a drifting buoy measures. It is the right number to compare against
# canon's surface-speed targets.
#
# It is the WRONG number to advect a 300 m warm layer with. The layer-mean Ekman velocity
# is the Ekman TRANSPORT spread through the layer, M/h where M = tau/(rho f) [m^2/s]. At
# tau=0.1 Pa and 40 deg that is ~1 m^2/s over 300 m = 0.003 m/s, against a skin drift of
# ~0.15 m/s -- a factor of ~40.
#
# v12 used the skin drift for both, and it dominated: a diagnostic on the first v13 run
# showed 91% of cells at 30-50N flowing SOUTHWARD at a mean 0.127 m/s, which is not
# circulation at all, it is the Ekman drift under the westerlies swamping a geostrophic
# signal of p50 0.028 m/s. Every SST anomaly computed from it came out near zero, including
# Palantine at +0.09 C against canon's +3 C.
#
# So both are computed and kept separate: u_drift for the surface-speed comparison,
# u_layer for advection.
tau = np.hypot(tx, ty)
U10 = np.sqrt(tau / (RHO_A * CD_OCE + 1e-30))
uw = np.where(tau > 1e-6, U10 * tx / (tau + 1e-30), 0.0)
vw = np.where(tau > 1e-6, U10 * ty / (tau + 1e-30), 0.0)
sgn = np.where(LAT[:, None] >= 0, 1.0, -1.0)        # right in NH, left in SH
c45 = s45 = np.sqrt(0.5)
u_ek_skin = EKMAN_FRAC * (c45 * uw + sgn * s45 * vw)
v_ek_skin = EKMAN_FRAC * (-sgn * s45 * uw + c45 * vw)

# layer-mean Ekman: transport M = tau/(rho f), rotated 90 deg (right in NH), divided by h
f_safe = np.where(np.abs(f) < 1e-5, np.sign(f) * 1e-5 + (f == 0) * 1e-5, f)[:, None]
Mx = ty / (RHO_W_OCEAN := 1027.0) / f_safe      # Ekman transport components
My = -tx / RHO_W_OCEAN / f_safe
u_ek_layer = np.where(ocean, Mx / h_safe, 0.0)
v_ek_layer = np.where(ocean, My / h_safe, 0.0)

u_drift = np.where(ocean, u_geo + u_ek_skin, 0.0)
v_drift = np.where(ocean, v_geo + v_ek_skin, 0.0)
u_s = np.where(ocean, u_geo + u_ek_layer, 0.0)     # layer-mean: what advects heat
v_s = np.where(ocean, v_geo + v_ek_layer, 0.0)

p = np.percentile(np.hypot(u_drift, v_drift)[ocean] * 100, [50, 90, 99, 99.9])
pl = np.percentile(np.hypot(u_s, v_s)[ocean] * 100, [50, 90, 99, 99.9])
print("\nsurface DRIFT speed (cm/s): p50 %.1f  p90 %.1f  p99 %.1f  p99.9 %.1f" % tuple(p))
print("   canon:                    p50 ~13          p99 ~84    WBC ~220")
print("LAYER-MEAN speed  (cm/s): p50 %.1f  p90 %.1f  p99 %.1f  p99.9 %.1f" % tuple(pl))
print("   (this is the field the SST step advects with)")
for lo, hi in ((50, 70), (30, 50), (10, 30)):
    m = ocean & (LAT[:, None] > lo) & (LAT[:, None] <= hi)
    print("      %3d..%3d N  layer-mean v %+.4f m/s, %.0f%% northward   (drift v %+.4f)"
          % (lo, hi, v_s[m].mean(), 100 * (v_s[m] > 0).mean(), v_drift[m].mean()))

# ---- western-boundary intensification ------------------------------------------------
def wbc(lo, hi):
    out = []
    for i in np.where((LAT > lo) & (LAT < hi))[0]:
        row = ocean[i]
        if not row.any() or row.all():
            continue
        for j in range(1, NCOL):
            if row[j] and not row[j - 1]:
                near, k = [], j
                while k < NCOL and row[k] and k - j < 30:
                    near.append(abs(v_geo[i, k])); k += 1
                far = []
                while k < NCOL and row[k]:
                    far.append(abs(v_geo[i, k])); k += 1
                if len(near) > 10 and len(far) > 20:
                    out.append(max(near) / (np.median(far) + 1e-30))
    return out

r = wbc(25, 45) + wbc(-45, -25)
print("   WBC intensification: n=%d  median %.1f  p90 %.1f   (canon ~5+)"
      % (len(r), np.median(r), np.percentile(r, 90)))

np.savez_compressed("l4_thermocline_v20%s.npz" % TAG,
                    h=h.astype(np.float32), h_eff=h_eff.astype(np.float32),
                    outcrop=outcrop, u_surf=u_s.astype(np.float32),
                    v_surf=v_s.astype(np.float32),
                    u_drift=u_drift.astype(np.float32), v_drift=v_drift.astype(np.float32), u_geo=u_geo.astype(np.float32),
                    v_geo=v_geo.astype(np.float32), g_prime=g_prime.astype(np.float32),
                    _meta=np.array(["v13 1.5-layer thermocline. h0=%.0f m DERIVED from "
                                    "Cearoi Ekman pumping/basin width/beta/stratification "
                                    "(Earth benchmark 357 m). g'(phi) latitude-varying from "
                                    "EBM SST with alpha(T), haline floor poleward of |lat| "
                                    "40.7 -- so g' is effectively constant across the four "
                                    "Norway test coasts. psi=0 on all land (island rule not "
                                    "yet applied)." % H0]))
json.dump(dict(H0_m=H0, h_median=round(float(np.median(ho)), 1),
               outcrop_pct=round(100.0 * n_out / int(ocean.sum()), 2),
               h_p10=round(float(np.percentile(ho, 10)), 1),
               h_p90=round(float(np.percentile(ho, 90)), 1),
               clip_high_pct=round(100.0 * n_hi / int(ocean.sum()), 2),
               drift_p50_cms=round(p[0], 1), layer_p50_cms=round(pl[0], 1),
               speed_p50_cms=round(p[0], 1), speed_p99_cms=round(p[2], 1),
               speed_p999_cms=round(p[3], 1),
               wbc_median=round(float(np.median(r)), 1)),
          open("l4_thermocline_v20%s_report.json" % TAG, "w"), indent=2)
print("\nwrote l4_thermocline_v20.npz  [%.0fs]" % (time.time() - t0))
