"""
sst_feedback_v13.py -- SST anomaly from the v13 1.5-layer surface currents, and the
verdict on the four Norway/Scotland coasts.

Steady-state SST under Newtonian relaxation to the atmospheric equilibrium the EBM sets:

        u . grad(T) + lambda (T - T_eq) = 0     ->     dT_ocean = -(u . grad T_eq) / lambda

lambda = 1/(3 months), the standard ocean-atmosphere thermal relaxation.

THE TEST. Canon (03_oceans_winds_currents_NARRATIVE) is explicit about the bar:
  "under the current steep temperature profile a mild northern coast needs something
   close to the +10 to +15 C of warming Earth's drift supplies, not the mere +4 C the
   retired flat profile suggested."
That is the Norway number: coastal SST measured against the ZONAL MEAN at the same
latitude, which is how Earth's North Atlantic Drift anomaly is quoted. Both are
reported below -- the advective anomaly dT, and the coast-vs-zonal-mean contrast that
canon's figure actually refers to.

Four coasts, per author ruling: L/P's northern fjord coast, Maris, Sironia, Kal Torith.
Their longitudes come from the v11b component registry, not from v12's single Sill test
point at 100E (which now sits inside Maris after the v13 re-registration).

AUTHOR RULING ON A SHORTFALL (2026-09-14): "Report, then fix only the known bug." So
this script reports the honest number and diagnoses it. It does not tune toward +10 C.

KNOWN LIMITATION, stated not hidden. This advects temperature kinematically: the heat a
current delivers is treated as proportional to u.grad(T) alone, with no dependence on how
THICK the warm layer is. Physically a 700 m warm layer moving at 10 cm/s delivers several
times the heat of a 150 m layer at the same speed. The 1.5-layer step just produced h(x,y),
so the layer-weighted heat transport is computed alongside as a diagnostic, and the two
are compared. Where they disagree, the kinematic number is the conservative one.
"""
import json, sys, time
import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

t0 = time.time()
R_M   = 6530.0 * 1.60934 * 1000.0
RHO_W, CP_W = 1027.0, 3990.0
LAMBDA = 1.0 / (3 * 30 * 86400.0)      # 3-month relaxation
ANOM_CAP = 15.0                         # physical ceiling; v12 used 8 -- see note below
NROW, NCOL = 2625, 5250

print("=" * 78)
print("v13 SST FEEDBACK  --  the four Norway/Scotland coasts")
print("=" * 78)

land = np.load("g9_land_v11b.npy")
ocean = ~land
T = np.load("l5_winds_v13.npz")["T"].astype(np.float64)
import os
TAG = os.environ.get("TAG", "")
TH = np.load("l4_thermocline_v13%s.npz" % TAG)
u_s, v_s = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
h = TH["h"].astype(np.float64)
outcrop = TH["outcrop"]

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
phi = np.radians(LAT)
cosp = np.cos(phi)
DPHI = np.radians(180.0 / NROW)
DLAM = np.radians(360.0 / NCOL)

# ---- gradient of the equilibrium field ------------------------------------------------
# Row runs SOUTHWARD, so a plain axis-0 difference is -dT/dy. Written explicitly.
dT_dx = (np.roll(T, -1, 1) - np.roll(T, 1, 1)) / (2 * DLAM * R_M * np.maximum(cosp, 5e-3)[:, None])
dT_dy = np.zeros_like(T)
dT_dy[1:-1] = -(T[2:] - T[:-2]) / (2 * DPHI * R_M)

adv = np.where(ocean, u_s * dT_dx + v_s * dT_dy, 0.0)
sst_anom = np.clip(np.where(ocean, -adv / LAMBDA, 0.0), -ANOM_CAP, ANOM_CAP)
n_cap = int((np.abs(-adv / LAMBDA) > ANOM_CAP)[ocean].sum())
print("\nSST anomaly: range %.2f .. %.2f C, %.2f%% of ocean at the +-%.0f C cap"
      % (sst_anom[ocean].min(), sst_anom[ocean].max(),
         100.0 * n_cap / ocean.sum(), ANOM_CAP))
print("   NOTE: v12 capped at +-8 C. That cap is BELOW the +10..+15 C canon asks the")
print("   northern coasts to show, so it would have made the test unpassable by")
print("   construction. Raised to +-15 C, the top of canon's own stated range.")
pc = np.percentile(sst_anom[ocean], [1, 25, 50, 75, 99])
print("   percentiles: 1%% %.2f  25%% %.2f  50%% %.2f  75%% %.2f  99%% %.2f"
      % tuple(pc))

# ---- SST field and its zonal mean -----------------------------------------------------
sst = np.where(ocean, T + sst_anom, np.nan)
zonal = np.array([np.nanmean(sst[i]) if ocean[i].any() else np.nan for i in range(NROW)])

# ---- layer-weighted heat transport, as a cross-check ----------------------------------
# northward heat flux per unit width, rho cp h v (T - T_ref); a thick warm layer carries
# more heat than a thin one at the same speed, which the kinematic anomaly above ignores.
T_REF = -1.9
qy = np.where(ocean & ~outcrop, RHO_W * CP_W * h * v_s * (sst - T_REF), 0.0)

# ---- the four coasts ------------------------------------------------------------------
# Registry extents (v11b): L/P lat -16.3..59.3 lon 1.2..87.1 | Maris 47.1..69.6 / 77.7..116.5
# Sironia 51.2..70.3 / 334.1..360.0 | Kal Torith 46.7..72.4 / 196.0..227.4
COASTS = [
    ("L/P north fjord coast", 54.0, 59.3, 30.0, 78.0),
    ("Maris",                 55.0, 69.6, 74.0, 116.5),
    ("Sironia",               53.0, 70.3, 330.0, 360.0),
    ("Kal Torith",            50.0, 72.4, 196.0, 227.4),
]

def coastal_ring(la0, la1, lo0, lo1, width=6):
    """Ocean cells within `width` cells of land, inside the box."""
    from scipy import ndimage
    box = np.zeros((NROW, NCOL), bool)
    r = (LAT >= la0) & (LAT <= la1)
    c = ((LON >= lo0) & (LON <= lo1)) if lo1 > lo0 else ((LON >= lo0) | (LON <= lo1))
    box[np.ix_(r, c)] = True
    near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=width)
    return box & ocean & near_land

print("\n" + "=" * 78)
print("THE FOUR COASTS  --  canon asks for +10 to +15 C of drift warming")
print("=" * 78)
print("%-24s %9s %9s %9s %9s" % ("coast", "SST C", "zonal C", "vs zonal", "adv dT"))
results = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    m = coastal_ring(la0, la1, lo0, lo1)
    if m.sum() == 0:
        print("%-24s  no coastal ocean cells found" % nm)
        continue
    rows = np.where(m.any(axis=1))[0]
    s = float(np.nanmean(sst[m]))
    z = float(np.nanmean(zonal[rows]))
    a = float(np.nanmean(sst_anom[m]))
    results[nm] = dict(sst=round(s, 2), zonal=round(z, 2),
                       vs_zonal=round(s - z, 2), adv_anom=round(a, 2),
                       n_cells=int(m.sum()),
                       h_median=round(float(np.median(h[m & ~outcrop])) if (m & ~outcrop).any() else 0.0, 0),
                       outcrop_frac=round(float(outcrop[m].mean()), 3))
    print("%-24s %9.2f %9.2f %+9.2f %+9.2f" % (nm, s, z, s - z, a))

print("\n%-24s %9s %9s %9s" % ("", "warm h m", "outcrop", "cells"))
for nm, d in results.items():
    print("%-24s %9.0f %8.0f%% %9d" % (nm, d["h_median"], 100 * d["outcrop_frac"], d["n_cells"]))

# ---- Palantine WBC, re-derived fresh ---------------------------------------------------
print("\n--- Palantine western-boundary current (re-derived, not inherited) ---")
pm = coastal_ring(28.0, 42.0, 60.0, 80.0)
if pm.sum():
    rows = np.where(pm.any(axis=1))[0]
    ps, pz = float(np.nanmean(sst[pm])), float(np.nanmean(zonal[rows]))
    print("   Palantine coast SST %.2f C, zonal %.2f C, anomaly %+.2f C  (canon +3 C)"
          % (ps, pz, ps - pz))
    results["Palantine WBC"] = dict(sst=round(ps, 2), zonal=round(pz, 2),
                                    vs_zonal=round(ps - pz, 2))

# ---- the Sill: is it passing warm water at all? ----------------------------------------
print("\n--- the Sill (west of Maris, 54-63N, 60-80E) ---")
sm = ocean & (LAT[:, None] >= 54) & (LAT[:, None] <= 63) & \
     ((LON >= 60) & (LON <= 80))[None, :]
if sm.sum():
    vn = float(np.nanmean(v_s[sm]))
    # Heat flux ACROSS a latitude line: sum rho cp h v (T-Tref) * dx along that line.
    # (The first version multiplied an area sum by dy and produced -90 PW, which is ~18x
    # Earth's entire poleward heat transport -- a units error, not a result.)
    i_sill = int(np.argmin(np.abs(LAT - 58.5)))
    dx_row = R_M * cosp[i_sill] * DLAM
    sel = sm[i_sill]
    qn = float(np.nansum(qy[i_sill][sel]) * dx_row / 1e15)
    print("   mean northward surface velocity %+.3f m/s  (%s)"
          % (vn, "poleward -- the Sill is passing warm water" if vn > 0
             else "EQUATORWARD -- no warm inflow through the Sill"))
    print("   layer-weighted northward heat flux %+.2f PW" % qn)
    results["Sill"] = dict(v_north=round(vn, 4), heat_PW=round(qn, 3))

verdict = {k: v["vs_zonal"] for k, v in results.items() if "vs_zonal" in v}
coast_vals = [v for k, v in verdict.items() if k in dict((c[0], 1) for c in COASTS)]
print("\n" + "=" * 78)
print("VERDICT: coasts meeting canon's +10 C bar: %d of 4   (values %s)"
      % (sum(1 for v in coast_vals if v >= 10.0),
         ", ".join("%+.1f" % v for v in coast_vals)))
print("=" * 78)

np.savez_compressed("sst_feedback_v13%s.npz" % TAG,
                    sst=sst.astype(np.float32), sst_anom=sst_anom.astype(np.float32),
                    zonal=zonal.astype(np.float32), qy=qy.astype(np.float32),
                    _meta=np.array(["v13 SST feedback on the 1.5-layer surface currents. "
                                    "Anomaly cap raised 8->15 C (v12's 8 sat below canon's "
                                    "own +10..+15 target). Coast metric is coastal SST minus "
                                    "the zonal mean at the same latitude, the way Earth's "
                                    "North Atlantic Drift anomaly is quoted."]))
json.dump(results, open("sst_feedback_v13%s_report.json" % TAG, "w"), indent=2)
print("\nwrote sst_feedback_v13.npz, sst_feedback_v13_report.json  [%.0fs]" % (time.time() - t0))
