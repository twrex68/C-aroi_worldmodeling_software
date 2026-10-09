"""Patcher (S12): cearoi_erosion_v5 -> v6. acc_crit_km2 may be a per-cell (H, W) FIELD (the R88 sweep finding: a
channel-initiation area on small lone stamps leaves them diffusion-only and flat-topped -- mesas; ranges need it for
valley spacing, lones do not). A scalar keeps v5's code path exactly (null regression in test_cearoi_erosion_v6)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
e = (S / "cearoi_erosion_v5.py").read_text(encoding="utf-8")
e = e.replace('"""Erosion/transport engine v5 --', '"""Erosion/transport engine v6 -- v5 with acc_crit_km2 accepted as a per-cell (H, W) field (a scalar keeps\n'
              'v5\'s path bit-for-bit): the channel-initiation area can differ by class (ranges vs lones).\n\nErosion/transport engine v5 --', 1)
k_old = '''@njit(cache=True)
def incise_implicit_crit(order, recv, z, acc, dist_m, protect, k_field, m_exp, dt, acc_crit):'''
assert e.count(k_old) == 1
k_new = '''@njit(cache=True)
def incise_implicit_critf(order, recv, z, acc, dist_m, protect, k_field, m_exp, dt, acc_crit_f):
    """incise_implicit_crit with a per-cell channel-initiation area."""
    N = order.shape[0]
    for i in range(N):
        c = order[i]
        r = recv[c]
        if r < 0 or protect[c]:
            continue
        if acc[c] < acc_crit_f[c]:
            continue
        if z[r] >= z[c]:
            continue
        a = k_field[c] * (acc[c] ** m_exp) * dt / dist_m[c]
        z[c] = (z[c] + a * z[r]) / (1.0 + a)


''' + k_old
e = e.replace(k_old, k_new, 1)
# the option handling: detect a field
o1 = "    lem_on = (uplift is not None) or (ceiling is not None) or (acc_crit_km2 > 0) or (stop is not None)\n"
assert e.count(o1) == 1
e = e.replace(o1, "    acc_field = None\n    if not np.isscalar(acc_crit_km2):\n        acc_field = np.ascontiguousarray(np.asarray(acc_crit_km2, np.float64).ravel())\n"
              "        if acc_field.shape[0] != H * W:\n            raise ValueError('acc_crit_km2 field must be (H, W)')\n"
              "    acc_on = acc_field is not None or acc_crit_km2 > 0\n"
              "    lem_on = (uplift is not None) or (ceiling is not None) or acc_on or (stop is not None)\n", 1)
o2 = "    if acc_crit_km2 > 0:\n        used_kernels[used_kernels.index(incise_implicit)] = incise_implicit_crit\n"
assert e.count(o2) == 1
e = e.replace(o2, "    if acc_field is not None:\n        used_kernels[used_kernels.index(incise_implicit)] = incise_implicit_critf\n"
              "    elif acc_crit_km2 > 0:\n        used_kernels[used_kernels.index(incise_implicit)] = incise_implicit_crit\n", 1)
o3 = "        if acc_crit_km2 > 0:\n            incise_implicit_crit("
assert e.count(o3) == 1
e = e.replace(o3, "        if acc_field is not None:\n            incise_implicit_critf(order, recv, z64.ravel(), acc, dist_m, prot, k_f, p[\"m_exp\"], p[\"dt\"], acc_field)\n"
              "        elif acc_crit_km2 > 0:\n            incise_implicit_crit(", 1)
e = e.replace("acc_crit_km2=float(acc_crit_km2),", "acc_crit_km2=(\"field\" if acc_field is not None else float(acc_crit_km2)),", 1)
(S / "cearoi_erosion_v6.py").write_text(e, encoding="utf-8")
t = (S / "test_cearoi_erosion_v5.py").read_text(encoding="utf-8")
t = t.replace("import cearoi_erosion_v5 as E5", "import cearoi_erosion_v6 as E5\nimport cearoi_erosion_v5 as E5_prev").replace("test_cearoi_erosion_v5", "test_cearoi_erosion_v6")
t = t.replace('if __name__ == "__main__":\n    f1()', '''def f7():
    """v6: a per-cell acc_crit field equal to a scalar everywhere == the scalar path (v5) bit-for-bit; a field with
    +inf on a masked region gives no incision there only."""
    z, geom, prot, out = rough_block()
    prm = dict(K=1e-2, D=0.0, n_steps=5, dt=1e5, Kc=1e6, S_dep=0.0)
    U = np.full(z.shape, 1e-3)
    a, _ = E5_prev.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=10.0)
    b, _ = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=np.full(z.shape, 10.0))
    c, _ = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=10.0)
    assert np.array_equal(a, b) and np.array_equal(a, c), "F7 field != scalar"
    f = np.zeros(z.shape); f[:, :64] = 1e9
    d, _ = E5.erode(z, geom=geom, protect=prot, outlets=out, params=prm, uplift=U, acc_crit_km2=f)
    mv = (prot == 0) & ~out
    left = mv.copy(); left[:, 64:] = False
    exp = z.astype(np.float64) + 5 * 1e-3 * 1e5
    assert np.array_equal(d[left], exp.astype(np.float32)[left]), "F7 masked region incised"
    print("F7 acc_crit field: uniform field == scalar == v5 bit-for-bit; +inf region not incised  OK")


if __name__ == "__main__":
    f7()
    f1()''', 1)
(S / "test_cearoi_erosion_v6.py").write_text(t, encoding="utf-8")
print("engine v6 + test written")
