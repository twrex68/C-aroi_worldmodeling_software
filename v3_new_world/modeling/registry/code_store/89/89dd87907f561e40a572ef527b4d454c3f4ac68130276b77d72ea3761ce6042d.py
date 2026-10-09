"""
warming_levers_v14.py -- what it would take to add another 1-2 C, costed.

BASELINE (v14): per-sea drift heat 18.5-20.3 W/m2; coastal SST L/P north 6.71, Sironia 6.16,
Maris 4.87, Kal Torith 4.35 C.

    warming = rho cp Q dT_io / (A B),    Q = n_channels * g' h^2 / (2 f) * entrainment

A production check first, because it decides which terms are even available as levers:
convecting a 500 m winter mixed layer over one 7e12 m^2 sea once per Cearoi year supplies
~65 Sv of dense water. The overflow only carries ~4 Sv. Dense-water PRODUCTION is therefore
not the constraint -- the hydraulic control at the mouth is. So raising winter cooling does
nothing; raising g', h, n, or lowering A does.
"""
import json, numpy as np
from scipy import ndimage

NROW, NCOL = 2625, 5250
RHO_W, CP_W, B_DAMP, DERATE = 1027.0, 3990.0, 2.09, 0.67
R_M = 6530.0 * 1.60934 * 1000.0
rep = json.load(open("sst_overturning_v14_report.json"))
seas = {s["sea"]: s for s in rep["seas"]}
coasts = rep["coasts"]

print("=" * 78); print("BASELINE"); print("=" * 78)
for nm, s in seas.items():
    print("   %-14s %5.2f M sq mi  g' %.4f  %4.1f Sv  %5.1f W/m2  -> %+4.1f C"
          % (nm, s["area_M_sq_mi"], s["g_prime"], s["Q_total_sv"], s["flux_W_m2"], s["warming_C"]))
print("   coasts: " + "  ".join("%s %.2f" % (k, v["sst"]) for k, v in coasts.items()))

def project(label, area_scale=1.0, g_scale=1.0, n_ch=1.0, h_scale=1.0, extra_Wm2=0.0, note=""):
    """Recompute per-sea warming under a lever, and push it through to coastal SST."""
    out = {}
    for nm, s in seas.items():
        Q = s["Q_total_sv"] * n_ch * g_scale * h_scale**2
        A = s["area_M_sq_mi"] * area_scale * 2.59e6 * 1e6
        flux = RHO_W * CP_W * Q * 1e6 * s["dT_io"] / A + extra_Wm2
        out[nm] = flux / B_DAMP * DERATE
    # each coast takes its sea's warming; the delta vs baseline is what we report
    SEA_OF = {"L/P north fjord coast": "Marisian Sea", "Maris": "Marisian Sea",
              "Sironia": "Sironian Sea", "Kal Torith": "Torithic Sea"}
    dsst = {}
    for c, v in coasts.items():
        base_over = v["overturning"]
        sea = SEA_OF[c]
        scale = out[sea] / seas[sea]["warming_C"]
        dsst[c] = v["sst"] - base_over + base_over * scale
    gain = np.mean([dsst[c] - coasts[c]["sst"] for c in coasts])
    print("\n%-46s  mean gain %+.1f C" % (label, gain))
    print("   " + note)
    print("   new coastal SST: " + "  ".join("%s %.1f" % (k.split()[0], v) for k, v in dsst.items()))
    return gain, dsst

print("\n" + "=" * 78); print("LEVERS"); print("=" * 78)

project("L1  narrow each sea by 20% (walls moved in)", area_scale=0.80,
        note="A down 20% -> warming up 25%. Pure geometry, no new physics.")

project("L2  a second mouth in each sea", n_ch=2.0,
        note="Earth has three overflow channels (Denmark Strait, Faroe Bank, Wyville-Thomson).")

project("L3  widen the mouths ~30% (thicker overflow)", h_scale=1.15,
        note="Q goes as h^2, so a 15% thicker overflow layer is a 32% larger overflow.")

project("L4  salinity: haline density on top of thermal", g_scale=1.30,
        note="Brine rejection under winter ice. CORRECTNESS FIX, not a thumb on the scale.")

project("L5  sea-ice albedo feedback", extra_Wm2=8.0,
        note="Warm seas lose winter ice; albedo 0.6 -> 0.1 over the sea. Conservative +8 W/m2.")

print("\n" + "=" * 78)
print("COMBINATIONS")
print("=" * 78)
project("C1  L1 + L4  (narrow 20% + salinity)", area_scale=0.80, g_scale=1.30,
        note="two independent levers, one geometric one physical")
project("C2  L4 + L5  (salinity + ice albedo) -- no geometry change",
        g_scale=1.30, extra_Wm2=8.0,
        note="both are missing physics rather than design choices")
