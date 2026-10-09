"""
investigate_subpolar_gyre.py -- why is the N subpolar gyre 129 Sv against canon's 190?

Author ruling: investigate and explain whether the shortfall is problematic given the goals
to date, rather than either retiring 190 or tuning toward it.

THREE INDEPENDENT QUESTIONS, in the order that can actually settle it:

  1. What does SVERDRUP theory predict from the wind field alone? The interior meridional
     transport is V = curl(tau)/(rho beta); integrating it westward across a basin gives the
     gyre strength with no solver involved. If Sverdrup says ~130 the solver is faithful to
     its own winds and 190 is the outlier. If Sverdrup says ~190 the solver is losing
     something.
  2. Is the DIAGNOSTIC BOX still measuring a real object? v13's box was 48-70N, 0-120E.
     The v14/v15 sea walls now run through that box at 35E and 115E. A "gyre" measured
     across a partition is not one circulation.
  3. How much did the WALLS actually cost? v13a 119 -> v13b 140 (island rule) -> v14 129
     -> v15 129. The 11 Sv step at v14 is the ridges' form drag.
"""
import numpy as np, json
from PIL import Image

MR, MC = 656, 1312
OMEGA = 2 * np.pi / (28 * 3600)
R_M = 6530.0 * 1.60934 * 1000.0
RHO_W = 1027.0

def down(a, r=MR, c=MC):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32), mode="F").resize((c, r), Image.BOX), np.float64)

land = down(np.load("g9_land_v11b.npy").astype(np.float32)) > 0.5
ocean = ~land
curl = down(np.load("l5_winds_v13.npz")["curl"])
LAT = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
LON = np.linspace(0, 360, MC, endpoint=False)
phi = np.radians(LAT); cosp = np.cos(phi)
beta = 2 * OMEGA * cosp / R_M
DLAM = np.radians(360.0 / MC)

print("=" * 78)
print("N SUBPOLAR GYRE -- 129 Sv modelled vs 190 Sv canon")
print("=" * 78)

# ---- 1. Sverdrup prediction from the wind field alone ------------------------------------
# psi_sverdrup(x) = integral from the EASTERN boundary westward of curl(tau)/(rho beta) dx
print("\n[1] SVERDRUP PREDICTION (no solver -- wind field only)")
print("    %-16s %10s %10s" % ("band", "Sverdrup", "cells"))
for la0, la1, nm in ((48, 70, "48-70N"), (50, 65, "50-65N"), (45, 72, "45-72N")):
    rows = np.where((LAT > la0) & (LAT < la1))[0]
    peak = 0.0
    for i in rows:
        if not ocean[i].any():
            continue
        dx = R_M * cosp[i] * DLAM
        # integrate westward across each contiguous ocean run
        o = ocean[i]
        d = np.diff(np.concatenate(([0], o.view(np.int8), [0])))
        for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
            if b - a < 5:
                continue
            V = curl[i, a:b] / (RHO_W * beta[i])          # m^2/s per unit x
            psi = np.cumsum(V[::-1]) * dx                  # from the eastern edge westward
            peak = max(peak, np.abs(psi).max())
    print("    %-16s %8.0f Sv %9d" % (nm, peak / 1e6, len(rows)))

# ---- 2. is the diagnostic box still one circulation? -------------------------------------
print("\n[2] IS THE BOX MEASURING ONE OBJECT?")
print("    v13 diagnostic box: 48-70N, 0-120E")
print("    v15 sea walls cross it at 35E, 115E (Marisian) -- and the ring at 56N cuts it")
print("    so the box spans: open ocean 0-35E | Marisian Sea 35-115E | open 115-120E")
for tag, f in (("v13a psi=0 everywhere", "l4_ocean_v13.npz"),
               ("v13b island rule", "l4_ocean_v13b.npz"),
               ("v14 walls", "l4_ocean_v14.npz"),
               ("v15 walls + polar ring", "l4_ocean_v15.npz")):
    try:
        psi = np.load(f)["psi"].astype(np.float64)
    except Exception:
        continue
    def gyre(la0, la1, lo0, lo1):
        r0, r1 = np.searchsorted(-LAT, -la1), np.searchsorted(-LAT, -la0)
        c0, c1 = int(lo0 / 360 * MC), int(lo1 / 360 * MC)
        sub = psi[r0:r1, c0:c1]
        return float((sub.max() - sub.min()) / 1e6) if sub.size else float("nan")
    print("    %-24s canon box %5.0f | west of wall (0-35E) %5.0f | inside sea (35-115E) %5.0f"
          % (tag, gyre(48, 70, 0, 120), gyre(48, 70, 0, 35), gyre(48, 70, 35, 115)))

# ---- 3. where does the wind curl actually peak? -------------------------------------------
print("\n[3] WIND CURL BY LATITUDE (is the forcing there at all?)")
print("    %-8s %14s %14s" % ("lat", "mean |curl|", "ocean frac"))
for la in (40, 45, 50, 55, 60, 65, 70):
    i = int(np.argmin(np.abs(LAT - la)))
    o = ocean[i]
    print("    %-8d %12.3e %13.2f" % (la, np.abs(curl[i][o]).mean() if o.any() else 0, o.mean()))
