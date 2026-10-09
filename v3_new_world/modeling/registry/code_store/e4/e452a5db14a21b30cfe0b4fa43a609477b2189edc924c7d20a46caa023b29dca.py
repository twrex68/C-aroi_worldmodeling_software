"""
diag_advection_v17.py -- is the -4 C advective cooling at Maris and Kal Torith real?

The v17 SST field carries two ocean heat terms that were never compared with each other:

  dT_ocean = Q'/B_eff                 B_eff = 3.1 W/m2/K   (the overturning anomaly)
  dT_adv   = -(u.grad T)/LAMBDA       LAMBDA = 1/(90 days) (the wind-driven advection)

Both are ocean heat-flux convergence expressed as a temperature anomaly. They are damped by
different constants and only one of them was ever budget-checked. This script converts the
advective term into W/m2 and PW so it can be held to the SAME constraints the overturning was.
"""
import json
import numpy as np
from scipy import ndimage

R_M = 6530.0 * 1.60934 * 1000.0
RHO_W, CP_W = 1027.0, 3990.0
LAMBDA = 1.0 / (3 * 30 * 86400.0)
H_MIX, B_EFF = 75.0, 3.1
NROW, NCOL = 2625, 5250
ANOM_CAP = 15.0

land = np.load("g9_land_v11b.npy"); ocean = ~land
E = np.load("ebm_v17.npz"); T = E["T"].astype(np.float64)
TH = np.load("l4_thermocline_v17.npz")
u_s, v_s = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
h = TH["h_eff"].astype(np.float64)

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
phi = np.radians(LAT); cosp = np.cos(phi)
DPHI = np.radians(180.0 / NROW); DLAM = np.radians(360.0 / NCOL)
CA = (R_M**2) * DLAM * (np.sin(np.radians(LAT + 90.0 / NROW)) - np.sin(np.radians(LAT - 90.0 / NROW)))
AREA = np.repeat(CA[:, None], NCOL, 1)

def lonband(a, b):
    return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))

dT_dx = (np.roll(T, -1, 1) - np.roll(T, 1, 1)) / (2 * DLAM * R_M * np.maximum(cosp, 5e-3)[:, None])
dT_dy = np.zeros_like(T); dT_dy[1:-1] = -(T[2:] - T[:-2]) / (2 * DPHI * R_M)
adv_x = np.where(ocean, u_s * dT_dx, 0.0)
adv_y = np.where(ocean, v_s * dT_dy, 0.0)
adv = adv_x + adv_y
raw = np.where(ocean, -adv / LAMBDA, 0.0)
sst_adv = np.clip(raw, -ANOM_CAP, ANOM_CAP)

print("=" * 78); print("[1] WHAT DAMPING IS THE ADVECTION TERM ACTUALLY USING?"); print("=" * 78)
for nm, hh in (("mixed layer 75 m", H_MIX), ("warm layer, median h", float(np.median(h[ocean & (h > 0)])))):
    B_impl = RHO_W * CP_W * hh * LAMBDA
    print("   tau = 90 d over %-22s -> B_implied = %7.1f W/m2/K  (%.1fx B_eff=3.1, %.1fx B=2.09)"
          % (nm, B_impl, B_impl / B_EFF, B_impl / 2.09))
print("   The overturning anomaly is damped at 3.1. The advective anomaly, which is the same")
print("   kind of quantity, is damped %.0fx harder. One of the two numbers is wrong."
      % (RHO_W * CP_W * H_MIX * LAMBDA / B_EFF))

print("\n" + "=" * 78); print("[2] THE ADVECTIVE TERM AS A HEAT-FLUX CONVERGENCE"); print("=" * 78)
conv = np.where(ocean, -RHO_W * CP_W * H_MIX * adv, 0.0)          # W/m2, mixed-layer depth
conv_h = np.where(ocean, -RHO_W * CP_W * h * adv, 0.0)            # W/m2, full warm layer
oc = ocean
for nm, f in (("over the 75 m mixed layer", conv), ("over the warm layer h", conv_h)):
    net = (f * AREA).sum() / 1e15
    gross = (np.abs(f) * AREA).sum() / 1e15
    p = np.percentile(np.abs(f[oc]), [50, 90, 99, 99.9])
    print("   %-26s net %+8.3f PW | gross |.| %7.2f PW" % (nm, net, gross))
    print("   %-26s |W/m2| p50 %6.1f  p90 %6.1f  p99 %7.1f  p99.9 %8.1f  max %8.0f"
          % ("", p[0], p[1], p[2], p[3], np.abs(f[oc]).max()))
print("   for scale: the whole overturning is 1.44 PW and 31-33 W/m2 inside the seas;")
print("   Earth's largest basin-scale ocean convergences are tens of W/m2.")

print("\n" + "=" * 78); print("[3] IMPLIED POLEWARD TRANSPORT BY THE ADVECTION FIELD"); print("=" * 78)
print("   integrate the convergence from the pole equatorward: F(lat) = -int_lat^90 conv dA")
row = (conv * AREA).sum(1)
Fpole = -np.cumsum(row) / 1e15
print("   %-8s %14s %14s" % ("lat", "F north (PW)", "ceiling"))
for la in (30, 40, 50, 56, 60, 70):
    i = int(np.argmin(np.abs(LAT - la)))
    print("   %-8d %14.2f %14s" % (la, Fpole[i], "2.77 PW" if la == 56 else ""))

print("\n" + "=" * 78); print("[4] HOW MUCH OF THE FIELD IS AT THE CAP?"); print("=" * 78)
capped = oc & (np.abs(raw) >= ANOM_CAP)
print("   cells at the +-15 C cap: %.2f%% of ocean (%.2f%% of ocean poleward of 50N)"
      % (100 * capped.sum() / oc.sum(),
         100 * (capped & (LAT[:, None] >= 50)).sum() / max((oc & (LAT[:, None] >= 50)).sum(), 1)))
print("   uncapped |dT_adv| p50 %.2f  p90 %.2f  p99 %.2f  max %.1f C"
      % tuple(list(np.percentile(np.abs(raw[oc]), [50, 90, 99])) + [np.abs(raw[oc]).max()]))

print("\n" + "=" * 78); print("[5] THE FOUR COASTS, DECOMPOSED"); print("=" * 78)
COASTS = [("L/P north fjord coast", 54.0, 59.3, 25.0, 78.0), ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0), ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)
print("%-22s %7s %7s %8s %8s %8s %8s %7s" %
      ("coast", "u cm/s", "v cm/s", "dTdx/km", "dTdy/km", "zonal C", "merid C", "cap %"))
out = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    tx = float(np.mean(-adv_x[m] / LAMBDA)); ty = float(np.mean(-adv_y[m] / LAMBDA))
    out[nm] = dict(u_cm_s=round(float(np.mean(u_s[m])) * 100, 2),
                   v_cm_s=round(float(np.mean(v_s[m])) * 100, 2),
                   dTdx_C_per_100km=round(float(np.mean(dT_dx[m])) * 1e5, 3),
                   dTdy_C_per_100km=round(float(np.mean(dT_dy[m])) * 1e5, 3),
                   zonal_C=round(tx, 2), merid_C=round(ty, 2),
                   total_C=round(float(np.mean(sst_adv[m])), 2),
                   pct_capped=round(100 * float((m & capped).sum()) / m.sum(), 1),
                   conv_W_m2=round(float(np.mean(conv[m])), 1))
    o = out[nm]
    print("%-22s %7.2f %7.2f %8.3f %8.3f %8.2f %8.2f %7.1f"
          % (nm, o["u_cm_s"], o["v_cm_s"], o["dTdx_C_per_100km"], o["dTdy_C_per_100km"],
             o["zonal_C"], o["merid_C"], o["pct_capped"]))
print("\n   implied convergence at each coast (W/m2): " +
      "  ".join("%s %+.0f" % (k.split()[0], v["conv_W_m2"]) for k, v in out.items()))

json.dump(dict(coasts=out,
               B_implied_mixed_layer=round(RHO_W * CP_W * H_MIX * LAMBDA, 1),
               net_PW=round(float((conv * AREA).sum() / 1e15), 4),
               gross_PW=round(float((np.abs(conv) * AREA).sum() / 1e15), 2),
               F_56N_PW=round(float(Fpole[int(np.argmin(np.abs(LAT - 56)))]), 3),
               pct_capped=round(100 * float(capped.sum()) / float(oc.sum()), 3)),
          open("diag_advection_v17.json", "w"), indent=2)
print("\nwrote diag_advection_v17.json")
