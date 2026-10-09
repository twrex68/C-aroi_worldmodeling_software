"""Scratch (agent_I): the half-disc step at 2 / 5 / 10 / 20 km on the ETOPO escarpment cells and on Sironia's seams."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage

SCR = Path(__file__).resolve().parent
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import l3_seam_grade_v1 as SG

RADII = (2.0, 5.0, 10.0, 20.0)
out = {}
for name in SG.CAL_WINDOWS + ("alps", "andes_central", "himalaya_front", "southern_alps_nz", "tibet_interior", "allegheny_plateau"):
    z0, dy0, dx0 = SG._etopo(name)
    z, dy, dx = z0, dy0, dx0
    water = z <= 0.5
    st, ny, nx, ok = SG._earth_step_field(z, dy, dx, water)
    e = ok & (st >= SG.CAL_SMIN)
    ys, xs = np.nonzero(e)
    row = {"n": int(ys.size)}
    for R in RADII:
        s, t = SG.half_disc_offsets(R)
        up = np.zeros(ys.size); dn = np.zeros(ys.size)
        for si, ti in zip(s, t):
            oy = (si * ny[ys, xs] - ti * nx[ys, xs]) / dy; ox = (si * nx[ys, xs] + ti * ny[ys, xs]) / dx
            up += ndimage.map_coordinates(z, [ys + oy, xs + ox], order=1, mode="nearest")
            dn += ndimage.map_coordinates(z, [ys - oy, xs - ox], order=1, mode="nearest")
        v = (up - dn) / len(s)
        row[f"{R:g}km"] = [round(float(np.percentile(v, q)), 0) for q in (50, 75, 90, 95, 99)]
    out[name] = row
    print(name, json.dumps(row))
(SCR / "multiscale_etopo.json").write_text(json.dumps(out, indent=1))

# the model: Sironia seams (the dry run's seam cells re-derived)
RF = PROJ / "intermediates/rf1"
