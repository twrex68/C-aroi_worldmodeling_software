"""Patcher (S12): l3_mountain_lem_v2 -> v3: engine v6; --acc-crit-lone (the channel-initiation area on LONE pixels;
default = --acc-crit): lones need acc 0 to avoid mesa tops (R88 sweep); the lone-identity gate = the highest cell at the
record summit +-1 m with every cell within 0.5 m of it inside 5 km (scorer v4's definition)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_mountain_lem_v2.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_mountain_lem_v2.py --', '"""\nl3_mountain_lem_v3.py -- v2 on engine v6 with a per-class channel-initiation area (--acc-crit-lone for lone\n'
              'pixels; lones incise freely to avoid mesa tops) and the lone-identity gate of scorer v4.\n\nl3_mountain_lem_v2.py --', 1)
assert p.count("import cearoi_erosion_v5 as E5") == 1
p = p.replace("import cearoi_erosion_v5 as E5", "import cearoi_erosion_v6 as E5", 1)
a1 = '    ap.add_argument("--acc-crit", type=float, default=0.0)\n'
assert p.count(a1) == 1
p = p.replace(a1, a1 + '    ap.add_argument("--acc-crit-lone", type=float, default=None)\n', 1)
a2 = "fill_mode=\"drain\", uplift=a.u0 * u, acc_crit_km2=a.acc_crit, stop=stop, track_mask=mtm)"
assert p.count(a2) == 1, p.count(a2)
p = p.replace(a2, "fill_mode=\"drain\", uplift=a.u0 * u, acc_crit_km2=acc_f, stop=stop, track_mask=mtm)", 1)
a3 = "    # ---- grow to balance\n"
assert p.count(a3) == 1
p = p.replace(a3, a3 + "    acc_lone = a.acc_crit if a.acc_crit_lone is None else a.acc_crit_lone\n"
              "    acc_f = a.acc_crit if acc_lone == a.acc_crit else np.where(cls == 5, acc_lone, a.acc_crit).astype(np.float64)\n", 1)
g_old = """        n_top = int((z[m] >= top - 0.5).sum())
        summit_bad += int(n_top != 1 or abs(top - float(z_rec[m].max())) > 1.0)"""
assert p.count(g_old) == 1
p = p.replace(g_old, """        ty_, tx_ = np.nonzero(m & (z >= top - 0.5))
        iy_, ix_ = np.unravel_index(np.argmax(np.where(m, z, -np.inf)), z.shape)
        spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * step if ty_.size else 0.0
        summit_bad += int(spread_km > 5.0 or abs(top - float(z_rec[m].max())) > 1.0)""", 1)
p = p.replace("params=dict(kalp=a.kalp, u0=a.u0, acc_crit_km2=a.acc_crit,", "params=dict(kalp=a.kalp, u0=a.u0, acc_crit_km2=a.acc_crit, acc_crit_lone_km2=acc_lone,", 1)
(S / "l3_mountain_lem_v3.py").write_text(p, encoding="utf-8"); print("lem v3 written")
