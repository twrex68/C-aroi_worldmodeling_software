"""
diag_velocity_v17.py -- where does the -30 cm/s southward flow at Maris and Kal Torith come
from, and is the velocity field fit to advect heat at all?

Two candidate culprits:
  (a) u_ek_layer = M/h.  Near the outcrop h -> 0, so the layer-mean Ekman velocity blows up.
  (b) the walled seas force a narrow return flow that the 40 km solve grid cannot resolve.
Also tested: is the field non-divergent?  u.gradT is only a heat convergence if it is.
"""
import numpy as np
from scipy import ndimage

R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
land = np.load("g9_land_v11b.npy"); ocean = ~land
TH = np.load("l4_thermocline_v17.npz")
u_s, v_s = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
u_g, v_g = TH["u_geo"].astype(np.float64), TH["v_geo"].astype(np.float64)
h, h_eff, outc = TH["h"].astype(np.float64), TH["h_eff"].astype(np.float64), TH["outcrop"]
u_ek, v_ek = u_s - u_g, v_s - v_g

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
cosp = np.cos(np.radians(LAT))
DPHI = np.radians(180.0 / NROW); DLAM = np.radians(360.0 / NCOL)
CA = (R_M**2) * DLAM * (np.sin(np.radians(LAT + 90.0/NROW)) - np.sin(np.radians(LAT - 90.0/NROW)))
AREA = np.repeat(CA[:, None], NCOL, 1)
def lonband(a, b): return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)

COASTS = [("L/P north fjord", 54.0, 59.3, 25.0, 78.0), ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0), ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]

print("=" * 78); print("[1] SPEED DISTRIBUTION -- is the field itself sane?"); print("=" * 78)
sp = np.hypot(u_s, v_s)[ocean] * 100
print("   |u_surf| cm/s  p50 %.2f  p90 %.2f  p99 %.2f  p99.9 %.1f  max %.0f"
      % tuple(np.percentile(sp, [50, 90, 99, 99.9]).tolist() + [sp.max()]))
print("   Earth: basin interior 1-5 cm/s, western boundary cores 100-200 cm/s.")
for cut in (50, 100, 200, 500):
    print("   cells faster than %4d cm/s: %7d  (%.4f%% of ocean)"
          % (cut, (sp > cut).sum(), 100 * (sp > cut).sum() / sp.size))

print("\n" + "=" * 78); print("[2] IS IT THE EKMAN / h DIVISION?"); print("=" * 78)
print("   %-18s %9s %9s %9s %9s %9s" % ("region", "h m", "outcrop%", "|u_geo|", "|u_ek|", "ek share"))
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    ug = np.hypot(u_g, v_g)[m].mean() * 100; ue = np.hypot(u_ek, v_ek)[m].mean() * 100
    print("   %-18s %9.1f %9.1f %9.2f %9.2f %8.0f%%"
          % (nm, h[m].mean(), 100 * outc[m].mean(), ug, ue, 100 * ue / max(ug + ue, 1e-9)))
thin = ocean & (h_eff < 50) & (~outc)
print("   ocean cells with 0 < h_eff < 50 m (the 1/h blow-up zone): %.3f%% of ocean, "
      "mean |u| there %.0f cm/s" % (100 * thin.sum() / ocean.sum(),
                                    np.hypot(u_s, v_s)[thin].mean() * 100 if thin.any() else 0))

print("\n" + "=" * 78); print("[3] IS THE FIELD NON-DIVERGENT?"); print("=" * 78)
# div(u) on the sphere, using the layer transport U = u*h (what actually carries heat)
Uh, Vh = u_s * h_eff, v_s * h_eff
dUdx = (np.roll(Uh, -1, 1) - np.roll(Uh, 1, 1)) / (2 * DLAM * R_M * np.maximum(cosp, 5e-3)[:, None])
Vc = Vh * cosp[:, None]
dVdy = np.zeros_like(Vh); dVdy[1:-1] = -(Vc[2:] - Vc[:-2]) / (2 * DPHI * R_M)
div = np.where(ocean, dUdx + dVdy / np.maximum(cosp, 5e-3)[:, None], 0.0)
scale = np.where(ocean, np.abs(Uh) + np.abs(Vh), 0.0)
L = 40e3
rel = np.abs(div) * L / np.maximum(scale, 1e-9)
print("   |div(U)|*L / |U|   p50 %.3f  p90 %.3f  p99 %.2f   (0 = perfectly non-divergent)"
      % tuple(np.percentile(rel[ocean], [50, 90, 99])))
print("   -> u.gradT is a heat CONVERGENCE only where this is small. Where it is O(1) the")
print("      term is manufacturing heat locally.")

print("\n" + "=" * 78); print("[4] WHERE IS THE SOUTHWARD FLOW AT MARIS AND KAL TORITH?"); print("=" * 78)
for nm, la0, la1, lo0, lo1 in COASTS[1:]:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    vg = v_g[m]; ve = v_ek[m]
    print("   %-12s  v_total %+6.1f = v_geo %+6.1f + v_ekman %+6.1f cm/s | southward cells %.0f%%"
          % (nm, v_s[m].mean() * 100, vg.mean() * 100, ve.mean() * 100, 100 * (v_s[m] < 0).mean()))
    q = np.percentile(v_s[m] * 100, [1, 25, 50, 75, 99])
    print("   %-12s  v percentiles cm/s: p1 %.0f  p25 %.0f  p50 %.0f  p75 %.0f  p99 %.0f"
          % ("", *q))
