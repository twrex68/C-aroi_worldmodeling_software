"""Fixtures for cearoi_erosion_v2 (S7-01). Run: python test_cearoi_erosion_v2.py

Audit counterexamples + the integration contracts the v1 suite never exercised:
t01 all-land interior depression routes fully under the edge-outlet boundary
policy (v1: filling changed zero pixels, 33 cells unrouted); t02 the 8,424 m rim
basin routes every cell on the float64 surface with strictly monotone fill;
t03 kernels REALLY compiled; t04 integrated run: protected cells untouched,
crest lowered, deposition occurred, mass balance closes; t05 rotation
equivariance; t06 restart equivalence; t07 stability at doubled dt;
t08 protected-cell deposition denial with mass carried downstream.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_erosion_v2 as E

FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


# t01 — audit: all-land 7x7 with interior depression, edge-outlet policy
z = np.full((7, 7), 100.0)
z[3, 3] = 50.0                                   # interior pit
edges = np.zeros((7, 7), bool)
edges[0] = edges[-1] = True
edges[:, 0] = edges[:, -1] = True
zf, recv, order = E.fill_and_route(z, edges, 1e-4, np.ones(8))
routed = (recv.reshape(7, 7) >= 0) | edges
check("t01_all_land_routes", bool(routed.all()) and zf[3 * 7 + 3] > 50.0,
      f"unrouted={int((~routed).sum())} pit_fill={zf[24]:.4f}")

# t02 — audit basin: 8,424 m rim, interior depression; float64 monotone fill
zb = np.full((21, 21), 8424.0)
zb[8:13, 8:13] = 8300.0                          # interior basin
zb[10, 0:11] = np.linspace(8000.0, 8290.0, 11)   # outlet channel to the edge
ob = np.zeros((21, 21), bool)
ob[10, 0] = True
zf2, recv2, order2 = E.fill_and_route(zb, ob, 1e-4, np.ones(8))
ok_all = bool(((recv2.reshape(21, 21) >= 0) | ob).all())
mono = all(zf2[c] > zf2[recv2[c]] for c in range(21 * 21) if recv2[c] >= 0)
check("t02_rim_basin_monotone", ok_all and mono)

# t04 — integrated run on a cone island (also warms JIT for t03)
n = 64
yy, xx = np.mgrid[0:n, 0:n]
r = np.hypot(yy - n / 2, xx - n / 2)
cone = np.maximum(0.0, 3000.0 * (1 - r / (n / 2 - 4))).astype(np.float64)
ocean = cone <= 0.0
protect = np.zeros((n, n), np.uint8)
protect[30:34, 20:24] = 1                        # a protected patch on the flank
z0 = cone.copy()
# amplified K so effects are visible at fixture scale; magnitude calibration to
# the R24 8-12% crest target is the BENCHMARK's job, not this test's
z1, rep = E.erode(cone, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                  protect=protect, outlets=ocean,
                  params=dict(n_steps=6, K=2.0e-4), jitter=1.0)
z0_32 = z0.astype(np.float32)                    # protected cells: only the cast
prot_same = float(np.abs(z1[protect > 0] - z0_32[protect > 0]).max())
mean0 = float(z0[~ocean].mean())
mean1 = float(z1[~ocean].mean())
max_cut = float((z0_32 - z1)[~ocean].max())
dep_total = sum(s["deposited"] for s in rep["steps"])
bal = max(abs(s["balance_err"]) for s in rep["steps"])
ero = max(s["eroded_m_km2"] for s in rep["steps"])
check("t04_integrated", prot_same == 0.0 and mean1 < mean0 and max_cut > 1.0
      and dep_total > 0 and ero > 0 and bal <= max(1e-6 * max(ero, 1.0), 1e-6),
      f"prot_dev={prot_same} mean {mean0:.1f}->{mean1:.1f} max_cut={max_cut:.1f} "
      f"dep={dep_total:.1f} bal_err_max={bal:.2e}")

# t03 — kernels really compiled (after the warm run above)
try:
    E.require_compiled()
    check("t03_compiled", True, str(rep["compiled"]))
except RuntimeError as e:
    check("t03_compiled", False, str(e))

# t05 — rotation equivariance (square steps, asymmetric terrain)
rng = np.random.default_rng(11)
za = 1000.0 + 500.0 * rng.random((48, 48))
za[0:6, :] = 0.0                                 # sea strip at top
oa = za <= 0.0
pa = np.zeros((48, 48), np.uint8)
pa[20:24, 30:34] = 1
zr = np.rot90(za).copy()
orr = np.rot90(oa).copy()
pr = np.rot90(pa).copy()
outa, _ = E.erode(za, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                  protect=pa, outlets=oa, params=dict(n_steps=3), jitter=1.0)
outr, _ = E.erode(zr, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                  protect=pr, outlets=orr, params=dict(n_steps=3), jitter=1.0)
# tolerance: priority-flood heap tie-breaking is orientation-dependent on filled
# plateaus, and sediment cascades (Kc=5e-4) amplify a single different receiver
# into decimetre deposits; exact equivariance is impossible for D8. 0.25 m on
# 500 m relief (5e-4 relative) bounds that noise while catching a real
# directional bias (a broken step length or flux sign shows up in metres).
diff = float(np.abs(np.rot90(outa) - outr).max())
check("t05_rotation", diff < 0.25, f"max_dev={diff:.2e}")

# t06 — restart equivalence: 6 steps == 3 + 3
full, _ = E.erode(za, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                  protect=pa, outlets=oa, params=dict(n_steps=6), jitter=1.0)
half, _ = E.erode(za, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                  protect=pa, outlets=oa, params=dict(n_steps=3), jitter=1.0)
half2, _ = E.erode(half, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                   protect=pa, outlets=oa, params=dict(n_steps=3), jitter=1.0)
# the restart handoff is float32 by API (the pilot runs in ONE process anyway);
# quantized state feeds routing thresholds and sediment cascades, so sub-metre
# divergence is expected — a broken restart (stale state, re-run drift) shows
# up at many metres
rdiff = float(np.abs(full.astype(np.float64) - half2.astype(np.float64)).max())
check("t06_restart", rdiff < 1.0, f"max_dev={rdiff:.2e} (float32 handoff)")

# t07 — stability at doubled dt (implicit incision + sub-stepped diffusion)
big, repb = E.erode(cone, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                    protect=protect, outlets=ocean,
                    params=dict(n_steps=4, dt=4.0e4, diff_sub=4), jitter=1.0)
check("t07_stability", bool(np.isfinite(big).all())
      and float(big.max()) <= float(z0_32.max())
      and float(big.min()) >= -1.0, f"max={float(big.max()):.0f}")

# t08 — deposition denied on protected, mass carried downstream
zs = np.zeros((5, 40))
zs[2] = np.linspace(400.0, 0.0, 40)              # a single descending channel row
zs[[0, 1, 3, 4]] = 500.0
os_ = np.zeros((5, 40), bool)
os_[:, -1] = True
ps = np.zeros((5, 40), np.uint8)
ps[2, 20:28] = 1                                 # protected mid-channel run
zs0 = zs.copy()
zout, reps = E.erode(zs, step_km_y=1.0, step_km_x=1.0, cell_area_km2=1.0,
                     protect=ps, outlets=os_,
                     params=dict(n_steps=2, Kc=1.0e-9, dep_frac=0.9), jitter=1.0)
blk = sum(s["blocked_on_protected"] for s in reps["steps"])
prot_dev = float(np.abs(zout[ps > 0] - zs0.astype(np.float32)[ps > 0]).max())
bal8 = max(abs(s["balance_err"]) for s in reps["steps"])
check("t08_protected_deposition", blk > 0 and prot_dev == 0.0 and bal8 < 1e-6,
      f"blocked={blk:.2f} prot_dev={prot_dev} bal={bal8:.2e}")

print(("ALL GREEN" if not FAIL else "FAILURES: " + ", ".join(FAIL)))
sys.exit(1 if FAIL else 0)
