"""make_carve_windows_v5.py -- build l3_carve_windows_v5.py from v4 by exact-match replacement (v4 produced v4a/v4p3).

v5 = v4 + the Riftlands FLOOR RELEASE corrected. v1-v4 released `rift & protect & ~canyon & ~crater & ~courses`, reading the
R35-1 canyon mask as the walls; the mask is the REGION INSIDE the hard-wall contour (the core + the inner third), so
the canyon floor itself stayed protected (72% of the floor crop). R35-1: "hard canyon walls AT the yellow contour". v5
protects the WALL RING (an 8-px band inside the canyon boundary), the R78-2 authored rim band (cells where v16 differs
from v15), steep rift cells (|grad z| > 0.08) and the craters (+6 px) and their authored courses; everything else in
the rift class is the floor and is carved.
"""
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")


def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:80], s.count(old))
    return s.replace(old, new)


s = (SCRIPTS / "l3_carve_windows_v4.py").read_text(encoding="utf-8")
dst = SCRIPTS / "l3_carve_windows_v5.py"
if dst.exists():
    raise SystemExit("REFUSED: l3_carve_windows_v5.py exists")
s = rep(s, '"""\nl3_carve_windows_v4.py -- v3 + (1) NaN-safe runoff weights',
        '"""\nl3_carve_windows_v5.py -- v4 + the Riftlands FLOOR RELEASE corrected: the R35-1 canyon mask is the region INSIDE the\n'
        'hard-wall contour, not the walls, so v1-v4 kept the canyon floor protected. v5 protects the wall ring (8 px inside the\n'
        'canyon boundary), the R78-2 authored rim band (v16 != v15), steep rift cells (|grad z| > 0.08) and the craters; the\n'
        'rest of the rift class is the floor and is carved.\n\n'
        'l3_carve_windows_v4.py -- v3 + (1) NaN-safe runoff weights')
s = rep(s, '        released = (cls == CLS["rift"]) & protect0 & ~canyon & ~crater & ~chan_mask\n',
        '        # v5: walls = the ring just inside the canyon boundary + the R78-2 rim band + steep cells; the rest is floor\n'
        '        wall_ring = canyon & ~ndimage.binary_erosion(canyon, iterations=8)\n'
        '        z15w = np.asarray(np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")[sl], np.float32)\n'
        '        rim_band = z15w != z0\n'
        '        gy_, gx_ = np.gradient(z0.astype(np.float64))\n'
        '        steep = np.hypot(gy_, gx_) > (0.08 * 2000.0)\n'
        '        released = (cls == CLS["rift"]) & protect0 & ~wall_ring & ~rim_band & ~steep & ~crater & ~chan_mask\n')
s = rep(s, '    ap.add_argument("--tag", default="v4")', '    ap.add_argument("--tag", default="v5")')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name, len(s.splitlines()), "lines")
