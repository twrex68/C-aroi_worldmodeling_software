"""Scratch (agent_I): the seam statistic at a window of Sironia (debug)."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import l3_seam_grade_v1 as SG
import cearoi_native_geom_v1 as G9
RF = PROJ / "intermediates/rf1"
slug = "sironia"
y0, y1, x0, x1 = [int(v) for v in sys.argv[1:5]]
z = np.load(RF / "mountain_lem_20260927_v1_sironia/sironia_lem.npy")
F = np.load(RF / "uplift_field_20260927_v1_sironia/sironia_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17b_sironia/sironia_partition.npz")
cls, lake = P["cls"], P["lake_id"]
z_rec = np.asarray(np.load(RF / "partition_20260924_v17b_sironia/sironia_elev_feathered.npy", mmap_mode="r"), np.float32)
t = json.loads((RF / "uplift_field_20260927_v1_sironia/sironia_uplift_table.json").read_text(encoding="utf-8"))
kinds = {int(r["index"]): r["kind"] for r in t["uplands_v9"]["regions_v16"]["regions"]}
sw = (slice(0, 8192), slice(0, 8192))
cc, U, ucls, usub, land, water = SG.build_units(cls, lake, F, sw, z_rec, kinds, print)
nt = G9.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
dy, dx = nt.mean_step_km()
b = SG.boundary_cells(U, land)
bb = np.zeros_like(b); bb[y0:y1, x0:x1] = b[y0:y1, x0:x1]
ys, xs = np.nonzero(bb)
ny, nx = SG.seam_normals(U, land, ys, xs, dy, dx)
dr, e = SG.steps_multi(z, U, land, ys, xs, ny, nx, dy, dx)
for i in range(0, ys.size, max(1, ys.size // 40)):
    print(ys[i], xs[i], "unit", U[ys[i], xs[i]], SG.CLASS_NAME[int(ucls[U[ys[i], xs[i]]])], "n", round(ny[i], 2), round(nx[i], 2), "steps", np.round(dr[i], 0))
