"""Cëaroi render engine v2 — self-tests (python render.py --selftest). No project data needed."""
import os, tempfile
import numpy as np, cv2
import core, hydrology as hy
from core import Window, strips, gblur, fbm, sphere_xyz, up_rows

def _ok(name, cond, detail=""):
    print(f"  [{'PASS' if cond else 'FAIL'}] {name} {detail}")
    return bool(cond)

def t_fill():
    rng = np.random.default_rng(1)
    E = cv2.GaussianBlur(rng.normal(size=(300, 420)).astype(np.float32) * 400, (0, 0), 6) + 200
    out = np.zeros_like(E, bool); out[:, 0] = True; out[-20:, :] = True
    E[out] = -5
    eps = np.float32(0.01)
    F1, _ = hy.fill_depressions(E, out, eps, min_cells=10**9)          # single level reference
    F2, _ = hy.fill_depressions(E, out, eps, min_cells=4000)           # multires
    rec = hy.d8_receivers(F2, out)
    pits = int(((rec < 0) & ~out.ravel()).sum())
    return (_ok("fill: multires == single-level", np.allclose(F1, F2, atol=1e-3), f"max|d|={np.abs(F1-F2).max():.4g}")
            & _ok("fill: no interior pits", pits == 0, f"pits={pits}"))

def t_accum():
    rng = np.random.default_rng(2)
    E = cv2.GaussianBlur(rng.normal(size=(60, 80)).astype(np.float32) * 100, (0, 0), 3)
    out = np.zeros_like(E, bool); out[0, :] = out[-1, :] = out[:, 0] = out[:, -1] = True
    F, _ = hy.fill_depressions(E, out, np.float32(0.01))
    rec = hy.d8_receivers(F, out)
    acc = hy.flow_accumulation(rec, np.ones_like(E)).ravel()
    naive = np.ones(rec.size)
    for i in np.argsort(F.ravel())[::-1]:
        if rec[i] >= 0:
            naive[rec[i]] += naive[i]
    return _ok("accumulation == naive topological sum", np.allclose(acc, naive))

def t_strips():
    rng = np.random.default_rng(3)
    A = rng.normal(size=(1000, 700)).astype(np.float32)
    full = gblur(A, 40.0)
    st = np.zeros_like(full)
    for a, b, r0, r1 in strips(A.shape[0], rows=256, margin=256):
        st[r0:r1] = gblur(A[a:b], 40.0)[r0 - a:r1 - a]
    d = float(np.abs(full - st)[40:-40].max())
    win = Window(40, 60, 10, 30, 300)
    X = sphere_xyz(win); nf = fbm(X, 50, 5, 9)
    ns = np.zeros_like(nf)
    for a, b, r0, r1 in strips(win.H, rows=64, margin=64):
        ns[r0:r1] = fbm(sphere_xyz(win.rows(a, b)), 50, 5, 9)[r0 - a:r1 - a]
    return (_ok("pyramid blur: strips == full", d < 2e-3, f"max|d|={d:.2e}")
            & _ok("fbm: strips == full", np.array_equal(nf, ns)))

def t_up_rows():
    lo = np.arange(12, dtype=np.float32).reshape(3, 4)
    full = up_rows(lo, 30, 40, 0, 30)
    part = up_rows(lo, 30, 40, 10, 20)
    return _ok("up_rows: partial rows == full slice", np.allclose(full[10:20], part))

def t_l8_contract():
    d = tempfile.mkdtemp(); p = os.path.join(d, "l8_render_contract.npz")
    hy.write_l8_contract_template(p)
    l8 = hy.load_l8(dict(l8=p))
    win = Window(50, 70, 30, 50, 400)
    seg, s = hy.river_segments_l8(l8, win, 2)
    return _ok("L8 contract: template loads and projects", l8 is not None and seg.shape == (1, 4) and np.isfinite(seg).all())

def t_l8_grid():
    fd = np.zeros((481, 1024), np.int32); q = np.zeros((481, 1024), np.float32)
    r = int((84.375 - 40) / 168.75 * 481)
    c0, c1 = int(55 / 360 * 1024), int(65 / 360 * 1024)
    fd[r, c0:c1] = 1; q[r, c0:c1] = np.linspace(10, 500, c1 - c0)             # an eastward river along 40N
    win = Window(50, 70, 30, 50, 400)
    seg, s = hy.river_segments_l8(dict(flowdir_d8=fd, discharge_m3s=q), win, 2, thr_km2=2500.0)
    ok = seg.shape[0] > 0 and np.all(np.abs(seg[:, 1] - seg[:, 3]) < 1e-3) and np.all(seg[:, 2] > seg[:, 0])
    return _ok("L8 grid (pysheds D8) vectorises eastward", ok, f"segments={seg.shape[0]}")

def t_passes():
    import terrain as tr
    win = Window(0, 10, 0, 10, 400)
    H, W = win.H, win.W
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    E = (4000 * np.exp(-((xx - W / 2) / 25) ** 2)).astype(np.float32)          # N-S ridge through the middle
    dem = np.zeros((481, 1024), np.float32)
    passes = np.zeros((481, 1024), bool)
    cy, cx = int((84.375 - 5) / 168.75 * 481), int(5 / 360 * 1024)
    passes[cy, cx] = True; dem[cy, cx] = 1200.0
    d = tempfile.mkdtemp(); pp = os.path.join(d, "p.npy"); np.save(pp, passes)
    PC = np.zeros((H, W), bool)
    rep = tr.find_passes(dict(passes=pp), dem, win, np.ones((H, W), bool))
    rep = tr.apply_pass_notches(E, rep, win.km, PC)
    rep = tr.check_passes(E, rep, win.km, 64.0)
    return _ok("passes: ridge notched to col and flanked", len(rep) == 1 and rep[0]["preserved"] and rep[0]["flanked"],
               f"{rep[0] if rep else None}")

def run_all():
    print("Cëaroi render engine self-tests")
    r = [t_fill(), t_accum(), t_strips(), t_up_rows(), t_l8_contract(), t_l8_grid(), t_passes()]
    print(f"{sum(r)}/{len(r)} test groups passed")
    return all(r)

if __name__ == "__main__":
    raise SystemExit(0 if run_all() else 1)
