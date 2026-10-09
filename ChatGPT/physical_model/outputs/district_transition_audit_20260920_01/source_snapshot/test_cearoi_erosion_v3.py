"""Fixtures for cearoi_erosion_v3 (R29 step-2 repairs). Run: python test_cearoi_erosion_v3.py

Carried v2 groups: t01 all-land routing, t02 monotone fill, t03 compiled,
t04 integrated, t05 rotation, t06 restart, t07 stability, t08 protected
deposition. New repair fixtures: t09 F1 steepest counterexample (v2 picked the
diagonal), t10 F2 deposition cannot invert donors (v2: [30,29,0]→[30.4,40.6,0]),
t11 F3 volume conservation on unequal areas, t12 F4 the 250 m-grid case that
exploded v2's diffusion, t13 R30 preserve-basins mode (trapped budget, unfilled
rims), t14 R30 longitude wrap, t15 F1 network orientation on a tilted plane
(flood-parent routing points half the flow uphill; steepest must not).
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_erosion_v3 as E

FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


def run(z, protect, outlets, params=None, **kw):
    return E.erode(z, dy_km_row=1.0, dx_km_row=1.0, area_km2_row=1.0,
                   protect=protect, outlets=outlets, params=params, jitter=1.0,
                   **kw)


# t01 — all-land interior depression, edge-outlet policy: everything routes
z = np.full((7, 7), 100.0)
z[3, 3] = 50.0
edges = np.zeros((7, 7), bool)
edges[0] = edges[-1] = True
edges[:, 0] = edges[:, -1] = True
zf = E.fill_epsilon(z, edges, 1e-4, np.ones(8), False)
recv, dist = E.steepest_receivers(zf, edges, np.ones(7), np.ones(7),
                                  np.ones(7) * np.sqrt(2), False)
routed = (recv.reshape(7, 7) >= 0) | edges
check("t01_all_land_routes", bool(routed.all()) and zf[3 * 7 + 3] > 50.0)

# t02 — receivers strictly descend the conditioned surface
mono = all(zf[c] > zf[recv[c]] for c in range(49) if recv[c] >= 0)
check("t02_monotone", mono)

# t04 — integrated cone run (warms JIT for t03)
n = 64
yy, xx = np.mgrid[0:n, 0:n]
r = np.hypot(yy - n / 2, xx - n / 2)
cone = np.maximum(0.0, 3000.0 * (1 - r / (n / 2 - 4))).astype(np.float64)
ocean = cone <= 0.0
protect = np.zeros((n, n), np.uint8)
protect[30:34, 20:24] = 1
z0_32 = cone.astype(np.float32)
z1, rep = run(cone, protect, ocean, params=dict(n_steps=6, K=2.0e-4))
prot_dev = float(np.abs(z1[protect > 0] - z0_32[protect > 0]).max())
mean0 = float(cone[~ocean].mean())
mean1 = float(z1[~ocean].mean())
max_cut = float((z0_32 - z1)[~ocean].max())
dep_total = sum(s["deposited"] for s in rep["steps"])
bal = max(abs(s["balance_err"]) for s in rep["steps"])
ero = max(s["eroded_m_km2"] for s in rep["steps"])
check("t04_integrated", prot_dev == 0.0 and mean1 < mean0 and max_cut > 1.0
      and dep_total > 0 and ero > 0 and bal <= max(1e-6 * max(ero, 1.0), 1e-6),
      f"prot={prot_dev} mean {mean0:.1f}->{mean1:.1f} cut={max_cut:.1f} "
      f"dep={dep_total:.1f} bal={bal:.2e} nsub={rep['diff_substeps']}")

# t05 — rotation equivariance (square geometry, asymmetric terrain)
rng = np.random.default_rng(11)
za = 1000.0 + 500.0 * rng.random((48, 48))
za[0:6, :] = 0.0
oa = za <= 0.0
pa = np.zeros((48, 48), np.uint8)
pa[20:24, 30:34] = 1
outa, _ = run(za, pa, oa, params=dict(n_steps=3))
outr, _ = run(np.rot90(za).copy(), np.rot90(pa).copy(), np.rot90(oa).copy(),
              params=dict(n_steps=3))
diff = float(np.abs(np.rot90(outa) - outr).max())
check("t05_rotation", diff < 0.25, f"max_dev={diff:.2e}")

# t06 — restart equivalence through a float32 handoff
full, _ = run(za, pa, oa, params=dict(n_steps=6))
half, _ = run(za, pa, oa, params=dict(n_steps=3))
half2, _ = run(half, pa, oa, params=dict(n_steps=3))
rdiff = float(np.abs(full.astype(np.float64) - half2.astype(np.float64)).max())
check("t06_restart", rdiff < 1.0, f"max_dev={rdiff:.2e}")

# t07 — stability at doubled dt (substeps derived, F4)
big, repb = run(cone, protect, ocean, params=dict(n_steps=4, dt=4.0e4))
check("t07_stability", bool(np.isfinite(big).all())
      and float(big.max()) <= float(z0_32.max()) and float(big.min()) >= -1.0,
      f"nsub={repb['diff_substeps']}")

# t08 — deposition denied on protected; mass travels on
zs = np.zeros((5, 40))
zs[2] = np.linspace(400.0, 0.0, 40)
zs[[0, 1, 3, 4]] = 500.0
os_ = np.zeros((5, 40), bool)
os_[:, -1] = True
ps = np.zeros((5, 40), np.uint8)
ps[2, 20:28] = 1
zout, reps = run(zs, ps, os_, params=dict(n_steps=2, Kc=1.0e-9, dep_frac=0.9))
blk = sum(s["blocked_on_protected"] for s in reps["steps"])
pdev = float(np.abs(zout[ps > 0] - zs.astype(np.float32)[ps > 0]).max())
check("t08_protected_deposition", blk > 0 and pdev == 0.0)

# t09 — F1: steepest receiver, the review's 3x3 counterexample
z9 = np.full((3, 3), 50.0)
z9[1, 1] = 10.0
z9[1, 2] = 0.0        # cardinal: slope 10/1000
z9[0, 2] = -1.0       # diagonal: slope 11/1414 = 7.78 — flood pops it first
o9 = np.zeros((3, 3), bool)
o9[1, 2] = o9[0, 2] = True
zf9 = E.fill_epsilon(z9, o9, 1e-4, np.ones(8), False)
recv9, _ = E.steepest_receivers(zf9, o9, np.ones(3), np.ones(3),
                                np.ones(3) * np.sqrt(2), False)
got = recv9[1 * 3 + 1]
check("t09_steepest_receiver", got == 1 * 3 + 2,
      f"recv=({got // 3},{got % 3}) want (1,2) [v2 picked (0,2)]")

# t10 — F2: deposition cannot lift a cell above its donor
z10 = np.zeros((3, 3))
z10[1] = [30.0, 29.0, 0.0]
z10[0] = z10[2] = 100.0
o10 = np.zeros((3, 3), bool)
o10[1, 2] = True
zc = z10.copy()
zf10 = E.fill_epsilon(zc, o10, 1e-4, np.ones(8), False)
recv10, dist10 = E.steepest_receivers(zf10, o10, np.ones(3), np.ones(3),
                                      np.ones(3) * np.sqrt(2), False)
order10 = np.argsort(zf10, kind="stable").astype(np.int32)
ero10 = np.zeros(9)
ero10[3] = 50.0
acc10 = np.zeros(9)
E.accumulate_area(order10, recv10, np.ones(9) * 10, acc10)
E.route_sediment(order10, recv10, zc.ravel(), acc10, np.ones(9),
                 dist10, np.zeros(9, bool), np.zeros(9, bool), ero10,
                 5e-4, 0.5, 0.9, 0.15)
ok10 = zc[1, 1] < zc[1, 0] and zc[1, 2] <= zc[1, 1]
check("t10_no_donor_inversion", ok10,
      f"chain={np.round(zc[1], 2).tolist()} [v2 gave [30.4, 40.6, 0.0]]")

# t11 — F3: diffusion conserves VOLUME on unequal row areas
z11 = np.array([[10.0, 10.0, 10.0], [0.0, 0.0, 0.0]])
areas = np.array([1.0, 2.0])
vol0 = float((z11 * areas[:, None]).sum())
E.diffuse_volume(z11, np.zeros(6, bool), np.ones(2), np.ones(2), areas,
                 8.0e-3, 1.0, 2.0e4, 4, False)
vol1 = float((z11 * areas[:, None]).sum())
hsum_changed = abs(float(z11.sum()) - 30.0) > 1e-9
check("t11_volume_conserved", abs(vol1 - vol0) < 1e-9 and hsum_changed,
      f"dV={vol1 - vol0:.2e} (height sum changes: {hsum_changed})")

# t12 — F4: the 250 m-grid case that exploded v2 (D=2.4, dt=6e5)
z12 = (np.arange(25, dtype=np.float64).reshape(5, 5) % 10).copy()
nsub12 = E.derive_diff_substeps(2.4, 1.0, 6.0e5, 0.25)
E.diffuse_volume(z12, np.zeros(25, bool), np.full(5, 0.25), np.full(5, 0.25),
                 np.full(5, 0.0625), 2.4, 1.0, 6.0e5, nsub12, False)
check("t12_fine_grid_stable", bool(np.isfinite(z12).all())
      and float(np.abs(z12).max()) < 20.0,
      f"range=[{z12.min():.2f},{z12.max():.2f}] nsub={nsub12} "
      "[v2 gave -70,295..+47,637]")

# t13 — R30 preserve mode: closed marine basin traps, rim never spilled
z13_ = np.fromfunction(lambda y, x: 100.0 - 2.0 * np.minimum.reduce(
    [y, x, 15 - y, 15 - x]), (16, 16))          # plane falling to the edges
z13_[7:10, 7:10] = -50.0                        # closed deep basin
o13 = np.zeros((16, 16), bool)
o13[0] = o13[-1] = True
o13[:, 0] = o13[:, -1] = True
zp = z13_.copy()
outp, repp = E.erode(zp, dy_km_row=1.0, dx_km_row=1.0, area_km2_row=1.0,
                     protect=np.zeros((16, 16), np.uint8), outlets=o13,
                     params=dict(n_steps=2, K=2.0e-4), fill_mode="preserve")
trp = sum(s["trapped"] for s in repp["steps"])
outd, repd = E.erode(z13_.copy(), dy_km_row=1.0, dx_km_row=1.0,
                     area_km2_row=1.0, protect=np.zeros((16, 16), np.uint8),
                     outlets=o13, params=dict(n_steps=2, K=2.0e-4),
                     fill_mode="drain")
trd = sum(s["trapped"] for s in repd["steps"])
bal13 = max(abs(s["balance_err"]) for s in repp["steps"])
check("t13_preserve_basins", trp > 0 and trd == 0.0
      and repp["n_sinks"] >= 1 and bal13 < 1e-6,
      f"trapped={trp:.2f} (drain mode: {trd}) sinks={repp['n_sinks']} "
      f"bal={bal13:.2e}")

# t14 — R30 wrap: steepest path crosses the x seam
z14 = np.zeros((5, 8))
for x in range(8):
    z14[:, x] = [30.0, 20.0, 40.0, 60.0, 80.0, 70.0, 50.0, 25.0][x]
o14 = np.zeros((5, 8), bool)
o14[:, 1] = True                              # only outlet at x=1
zf14 = E.fill_epsilon(z14, o14, 1e-4, np.ones(8), True)
recv14, _ = E.steepest_receivers(zf14, o14, np.ones(5), np.ones(5),
                                 np.ones(5) * np.sqrt(2), True)
c14 = 2 * 8 + 7                               # cell at x=7 routes across seam
got14 = recv14[c14]
check("t14_wrap", got14 % 8 == 0 and abs(got14 // 8 - 2) <= 1,
      f"recv x={got14 % 8} (want 0 across the seam)")

# t15 — F1: network orientation on a tilted plane with ALL-edge outlets
# (flood-parent routing points the west half uphill toward the west edge;
# steepest must send essentially every interior cell due east)
z15 = np.fromfunction(lambda y, x: 1000.0 - 10.0 * x, (24, 24))
o15 = np.zeros((24, 24), bool)
o15[0] = o15[-1] = True
o15[:, 0] = o15[:, -1] = True
zf15 = E.fill_epsilon(z15, o15, 1e-4, np.ones(8), False)
recv15, _ = E.steepest_receivers(zf15, o15, np.ones(24), np.ones(24),
                                 np.ones(24) * np.sqrt(2), False)
east = 0
tot = 0
for y in range(2, 22):
    for x in range(2, 22):
        c = y * 24 + x
        tot += 1
        if recv15[c] == y * 24 + x + 1:
            east += 1
check("t15_orientation", east / tot > 0.95, f"east_frac={east / tot:.3f}")

# t03 — every kernel really compiled (after all modes have run)
try:
    E.require_compiled()
    check("t03_compiled", True)
except RuntimeError as e:
    check("t03_compiled", False, str(e))

print(("ALL GREEN" if not FAIL else "FAILURES: " + ", ".join(FAIL)))
sys.exit(1 if FAIL else 0)
