"""Scratch (agent_I): before / after scan steps on one unit's seam cells (debug)."""
import sys, json
from pathlib import Path
import numpy as np
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import l3_seam_grade_v1 as SG
import cearoi_native_geom_v1 as G9
RF = PROJ / "intermediates/rf1"
slug, unit, after = "sironia", int(sys.argv[1]), sys.argv[2]
z = np.load(RF / "mountain_lem_20260927_v1_sironia/sironia_lem.npy")
z2 = np.load(after)
F = np.load(RF / "uplift_field_20260927_v1_sironia/sironia_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17b_sironia/sironia_partition.npz")
z_rec = np.asarray(np.load(RF / "partition_20260924_v17b_sironia/sironia_elev_feathered.npy", mmap_mode="r"), np.float32)
t = json.loads((RF / "uplift_field_20260927_v1_sironia/sironia_uplift_table.json").read_text(encoding="utf-8"))
kinds = {int(r["index"]): r["kind"] for r in t["uplands_v9"]["regions_v16"]["regions"]}
cc, U, ucls, usub, land, water = SG.build_units(P["cls"], P["lake_id"], F, (slice(0, 8192), slice(0, 8192)), z_rec, kinds, lambda s: None)
nt = G9.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
dy, dx = nt.mean_step_km()
b = SG.boundary_cells(U, land) & (U == unit)
ys, xs = np.nonzero(b)
ny, nx = SG.seam_normals(U, land, ys, xs, dy, dx)
fm = np.isin(cc, SG.FRONT_CLASSES)
d1 = SG.steps_scan(z, U, land, fm, ys, xs, ny, nx, dy, dx)
d2 = SG.steps_scan(z2, U, land, fm, ys, xs, ny, nx, dy, dx)
dr, e = SG.steps_multi(z, U, land, ys, xs, ny, nx, dy, dx)
own = np.isfinite(dr[:, 0]) & (dr[:, 0] >= 0)
print("cells", ys.size, "owned", own.sum())
for i in np.nonzero(own)[0][:: max(1, own.sum() // 30)]:
    nb = U[min(8191, int(round(ys[i] + 3 * ny[i]))), min(8191, int(round(xs[i] + 3 * nx[i])))]
    print(ys[i], xs[i], "n", round(ny[i], 2), round(nx[i], 2), "other", nb, SG.CLASS_NAME.get(int(ucls[nb]), "-"), "before", np.round(d1[i]), "after", np.round(d2[i]), "z", round(float(z[ys[i], xs[i]])), round(float(z2[ys[i], xs[i]])))
