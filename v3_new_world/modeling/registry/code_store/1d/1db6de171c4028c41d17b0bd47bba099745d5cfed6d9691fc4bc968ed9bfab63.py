"""l02: the kernel on synthetic frames -- (1) isotropic 1 km cells, sea on the left, a 2,500 m block: the expected ceilings;
(1b) a 500 m lake; (2) a skewed frame: the kernel == brute force over every cliff top; (3) the frame == l3_drainage_integrity_v4._step_m
on real sheets (affine + azeq)."""
import sys
from pathlib import Path
import numpy as np

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import l3_sea_cliff_collapse_v1 as C
import l3_drainage_integrity_v4 as I4
import cearoi_s12_sheet_geom_v2 as SG

tn = np.tan(np.radians(35.0))
TYPES = (np.float64, np.uint8, np.float64, np.float64, np.int32, np.int32, np.float64, np.int32, np.int32, np.float64, np.float64, np.float64, np.uint8)


def run(cys, cxs, z, wk, wl, geo, ex=np.array([1, 0, 0, 0, 0], np.uint8)):
    land = wk == 0
    srcL, srcK = C.cliff_tops(land, wk, wl, ex)
    lmin = float(srcL[np.isfinite(srcL)].min())
    o = [np.empty(cys.size, t) for t in TYPES]
    C._evaluate(cys, cxs, z, wk, wl, srcL, srcK, geo, 1100.0, tn, lmin, 4096, *o)
    return o, srcL, lmin


geo = np.array([1.0, 0.0, 0.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])      # J = I, 1 km cells, lat 0
H, W = 40, 40
z = np.full((H, W), 2500.0, np.float32)
wk = np.zeros((H, W), np.uint8)
wk[:, :10] = 1
z[:, :10] = 0.0
wl = np.zeros((H, W), np.float32)
cys = np.full(5, 20, np.int64)
cxs = np.arange(10, 15).astype(np.int64)
o, srcL, lmin = run(cys, cxs, z, wk, wl, geo)
exp = [1100.0, 1100 + tn * 1000 * 1.0, 1100 + tn * 1000 * 2.0]
print("(1) ceilings", np.round(o[0], 3), "expected first three", np.round(exp, 3), "| run km", o[2], "| reach km", o[6],
      "| nearest offsets", list(zip(o[7], o[8])))
print("    numpy", [round(C.ceil_numpy(20, int(x), z, srcL, geo, 1100.0, tn, lmin), 3) for x in cxs])
z2 = z.copy(); wk2 = wk.copy(); wl2 = wl.copy()
wk2[:, 30:] = 3; z2[:, 30:] = 500.0; wl2[:, 30:] = 500.0
o2, _, _ = run(np.full(5, 20, np.int64), np.arange(25, 30).astype(np.int64), z2, wk2, wl2, geo)
print("(1b) lake 500 m, cols 25..29 ceilings", np.round(o2[0], 2), "kinds", o2[1], "levels", o2[3], "floor parts", o2[9], o2[10])
# (2) a skewed frame, random water
geo2 = np.array([1.0, 0.6, 0.2, 0.9, 0.7, 1.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
A = np.array([[0.7 * 1.0, 0.7 * 0.6], [1.3 * 0.2, 1.3 * 0.9]])
rng = np.random.default_rng(1)
H, W = 90, 90
z3 = np.full((H, W), 3000.0, np.float32)
wk3 = (rng.random((H, W)) < 0.004).astype(np.uint8)
wl3 = np.zeros((H, W), np.float32)
z3[wk3 > 0] = 0
cy3 = rng.integers(25, 65, 60).astype(np.int64); cx3 = rng.integers(25, 65, 60).astype(np.int64)
keep = wk3[cy3, cx3] == 0
cy3, cx3 = cy3[keep], cx3[keep]
o3, srcL3, lmin3 = run(cy3, cx3, z3, wk3, wl3, geo2)
sy, sx = np.nonzero(np.isfinite(srcL3))
err, bad = 0.0, 0
for i in range(cy3.size):
    oy, ox = sy - cy3[i], sx - cx3[i]
    d = np.hypot(A[0, 0] * oy + A[0, 1] * ox, A[1, 0] * oy + A[1, 1] * ox)
    c = (1100 + tn * 1000 * d).min()
    if c >= 3000:
        bad += int(not (o3[0][i] >= 3000))
    else:
        err = max(err, abs(c - o3[0][i]))
        bad += int(abs(c - o3[0][i]) > 1e-6)
print(f"(2) skewed frame: brute force over every cliff top vs the kernel: max err {err:.2e} m, mismatches {bad}, cells {cy3.size}")
for slug, (Hs, Ws) in (("maris", (8192, 8192)), ("sironia", (8192, 8192)), ("polnaria", (8192, 8192)), ("kal_torith", (6790, 8192))):
    g = SG.sheet_geom(slug, Hs, Ws)
    gp = np.ascontiguousarray(g.kernel_params(0, 0), np.float64)
    mx = mx2 = 0.0
    for (y, x) in ((100, 200), (4000, 4000), (6700, 1500), (2500, 7800)):
        a00, a01, a10, a11 = C._frame(float(y), float(x), gp)
        for (dy, dx) in ((1, 0), (0, 1), (3, -2), (-5, 7)):
            mine = np.hypot(a00 * dy + a01 * dx, a10 * dy + a11 * dx) * 1000.0
            ref = I4._step_m(float(y), float(x), float(dy), float(dx), gp)
            mx = max(mx, abs(mine - ref) / ref)
        f = g.geom_grid(np.array([float(y)]), np.array([float(x)]))
        fr = np.array([f["gyy"][0, 0], f["gyx"][0, 0], f["gxy"][0, 0], f["gxx"][0, 0]], np.float64)
        mx2 = max(mx2, float(np.max(np.abs(np.array([a00, a01, a10, a11]) - fr))))
    print(f"(3) {slug}: the frame vs integrity v4 _step_m max rel diff {mx:.2e}; vs the adapter's geom_grid (float32) max abs {mx2:.2e} km")
