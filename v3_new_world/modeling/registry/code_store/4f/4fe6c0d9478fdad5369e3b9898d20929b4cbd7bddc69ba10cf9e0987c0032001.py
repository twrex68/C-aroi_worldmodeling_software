"""Patcher (S12): shore feather v2 -> v3 (core, producer, test).
Finding on the v2 decision plate: 2x and 4x barely differ (4x changed FEWER px than 2x). The hold taper
T = max(3 A_peak, 3 px) grows with amplitude (48 km at 4x); the R23-3 cliff arcs (3-5% of the coast) and the river
mouths each damp ~T of coast on both sides, so the larger candidates are the most suppressed.
v3: T = max(A_peak, 3 px); the report gains the shoreline attenuation (share of shore px with w < 0.5, mean w)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
c = (S / "cearoi_shore_feather_v2.py").read_text(encoding="utf-8")
c = c.replace('"""cearoi_shore_feather_v2.py --', '"""cearoi_shore_feather_v3.py -- v2 with the hold taper T = max(A_peak, 3 px) (v2: 3 A_peak, which\n'
              'suppressed the larger candidates around every cliff arc and river mouth) and a shoreline-attenuation report.\n\n'
              'cearoi_shore_feather_v2.py --', 1)
old = "    T = max(3.0 * a_peak_km, 3.0 * px)\n"
assert c.count(old) == 1
c = c.replace(old, "    T = max(a_peak_km, 3.0 * px)\n", 1)
old2 = "    rep.update(rounds=rnd, topology_ok=bool(nv == 0),"
assert c.count(old2) == 1
c = c.replace(old2, "    sh = np.abs(phi_b) < px\n"
                    "    rep['shore_attenuation'] = dict(taper_km=round(T, 3), shore_px=int(sh.sum()),\n"
                    "                                    share_w_below_half=round(float((w_b[sh] < 0.5).mean()), 4) if sh.any() else 0.0,\n"
                    "                                    mean_w=round(float(w_b[sh].mean()), 4) if sh.any() else 0.0)\n" + old2, 1)
(S / "cearoi_shore_feather_v3.py").write_text(c, encoding="utf-8")
p = (S / "l3_shoreline_feather_v2.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_shoreline_feather_v2.py --', '"""\nl3_shoreline_feather_v3.py -- v2 on core v3 (hold taper T = max(A_peak, 3 px); shoreline attenuation\n'
              'reported).\n\nl3_shoreline_feather_v2.py --', 1)
assert p.count("import cearoi_shore_feather_v2 as SF") == 1
p = p.replace("import cearoi_shore_feather_v2 as SF", "import cearoi_shore_feather_v3 as SF", 1)
n = p.count('"shore_feather_v2"')
assert n == 3, n
p = p.replace('"shore_feather_v2"', '"shore_feather_v3"')
(S / "l3_shoreline_feather_v3.py").write_text(p, encoding="utf-8")
t = (S / "test_cearoi_shore_feather_v2.py").read_text(encoding="utf-8")
t = t.replace("cearoi_shore_feather_v2", "cearoi_shore_feather_v3").replace("test_cearoi_shore_feather_v2", "test_cearoi_shore_feather_v3")
(S / "test_cearoi_shore_feather_v3.py").write_text(t, encoding="utf-8")
print("v3 written")
