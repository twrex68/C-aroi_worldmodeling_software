"""
diag_outcrop_v17.py -- why are the three northern seas 90-100% outcropped, and is that a
result or a limitation?

h^2 = h0^2 + 2 f psi / g'(phi)   (Luyten-Pedlosky-Stommel, 1.5 layer)

LPS is a theory of the VENTILATED SUBTROPICAL GYRE. In an anticyclonic gyre psi < 0 with
Ekman pumping down, and h^2 grows: the warm layer thickens toward the gyre centre, which is
what a subtropical thermocline does. In a CYCLONIC subpolar gyre the sign flips and h^2 falls
through zero. Where it does, the theory is not saying "the warm layer is absent"; it is saying
"this water was never subducted from the subtropics, so my assumptions do not hold here".

That distinction matters because the model currently reads h^2 <= 0 as "barotropic", sets
h_eff = the full water column, and then computes u = transport / h_eff. On a shelf that
divides a gyre-scale transport by ~100 m and produces the 2 m/s cells that wrecked the
advective term.

Earth's check: the Nordic Seas ARE subpolar and DO outcrop by LPS, and they still carry a
300-700 m warm Atlantic layer -- maintained by the inflow over the Greenland-Scotland Ridge,
not by subduction. That is the same inflow this model already computes as the overflow.
"""
import json
import numpy as np

R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
RING_LAT, POLAR_RING = 56.0, 75.0
SECT = [(35.0, 115.0, "Marisian Sea"), (180.0, 250.0, "Torithic Sea"), (310.0, 30.0, "Sironian Sea")]

land = np.load("g9_land_v11b.npy"); ocean = ~land
depth = np.load("g9_bathy_v15.npy").astype(np.float64)
TH = np.load("l4_thermocline_v17.npz")
h, h_eff, outc = TH["h"].astype(np.float64), TH["h_eff"].astype(np.float64), TH["outcrop"]
gp = TH["g_prime"].astype(np.float64)
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
def lonband(a, b): return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))

print("=" * 78); print("[1] OUTCROP BY LATITUDE -- is it a subpolar signature or everywhere?"); print("=" * 78)
print("   %-14s %10s %10s" % ("band", "outcrop %", "median h (m) where present"))
for lo, hi in ((75, 90), (56, 75), (45, 56), (30, 45), (15, 30), (-15, 15), (-45, -15), (-60, -45), (-90, -60)):
    m = ocean & (LAT[:, None] > lo) & (LAT[:, None] <= hi)
    if not m.any(): continue
    hh = h[m & ~outc]
    print("   %4d..%4d      %8.1f%% %10s" % (lo, hi, 100 * outc[m].mean() / max(m.mean(), 1e-12) * m.mean() / max(m.mean(),1e-12) if False else 100*outc[m].mean(), ("%.0f" % np.median(hh)) if hh.size else "-"))
print("   Earth for comparison: the ventilated subtropical thermocline occupies roughly")
print("   15-45 deg in each hemisphere; poleward of the subpolar front LPS outcrops there too.")

print("\n" + "=" * 78); print("[2] THE THREE SEAS"); print("=" * 78)
print("   %-15s %8s %9s %9s %9s %9s" % ("sea", "outcrop%", "med H_col", "p10 H_col", "shelf<200m", "med h"))
rows = {}
for (w, e, nm) in SECT:
    m = ocean & (LAT[:, None] >= RING_LAT) & (LAT[:, None] <= POLAR_RING) & lonband(w, e)[None, :]
    H = np.clip(-depth[m], 1, 6000)
    hh = h[m & ~outc]
    rows[nm] = dict(outcrop_pct=round(100 * float(outc[m].mean()), 1),
                    H_col_median=round(float(np.median(H)), 0),
                    H_col_p10=round(float(np.percentile(H, 10)), 0),
                    shelf_pct=round(100 * float((H < 200).mean()), 1),
                    h_median=round(float(np.median(hh)), 0) if hh.size else 0.0)
    r = rows[nm]
    print("   %-15s %7.1f%% %9.0f %9.0f %8.1f%% %9.0f"
          % (nm, r["outcrop_pct"], r["H_col_median"], r["H_col_p10"], r["shelf_pct"], r["h_median"]))

print("\n" + "=" * 78); print("[3] WHAT SETS u WHERE IT OUTCROPS"); print("=" * 78)
print("   u = transport / h_eff, and h_eff = H_col when outcropped. So the SAME transport")
print("   gives a velocity that scales as 1/H_col:")
for H in (100, 200, 400, 1000, 3000):
    print("      transport 50 m2/s over a %4d m column -> %6.1f cm/s" % (H, 100 * 50.0 / H))
shelf = ocean & (LAT[:, None] >= RING_LAT) & (np.clip(-depth, 1, 6000) < 200)
print("   northern ocean cells shallower than 200 m: %.1f%% of the >56N ocean"
      % (100 * shelf.sum() / max((ocean & (LAT[:, None] >= RING_LAT)).sum(), 1)))
print("   and the coast boxes sample within 6 cells of land, i.e. preferentially those.")

print("\n" + "=" * 78); print("[4] WHAT THICKNESS WOULD THE INFLOW SUPPORT?"); print("=" * 78)
rep = json.load(open("sst_overturning_v17_report.json"))
print("   The seas are fed over a -427 m sill. A marginal sea fed over a sill carries its warm")
print("   layer ABOVE the sill: the interface cannot sit deeper than the crest or the dense")
print("   water would spill back out. That is an upper bound of 427 m.")
print("   A lower bound comes from the residence time: h = Q * tau / A.")
for s in rep["seas"]:
    Q = s["Q_total_sv"] * 1e6; A = s["area_M_sq_mi"] * 2.59e6 * 1e6
    for tau_yr in (1, 3, 5):
        if tau_yr == 1:
            print("   %-15s Q %5.1f Sv over %5.2f M sq mi:" % (s["sea"], s["Q_total_sv"], s["area_M_sq_mi"]), end="")
        print("  tau=%dyr -> %3.0f m" % (tau_yr, Q * tau_yr * 3.156e7 / A), end="")
    print()
print("   Earth: Nordic Seas Atlantic-water layer 300-700 m, inflow ~8 Sv, area ~1.1 M sq mi.")
json.dump(rows, open("diag_outcrop_v17.json", "w"), indent=2)
print("\nwrote diag_outcrop_v17.json")
