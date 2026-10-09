import sys
sys.path.insert(0, r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
import numpy as np
from scipy import ndimage
import lib_moat_v1 as M

SLUG = "alturasia"
ELEV = M.RF / "drainage_integrity_20261001_c2_alturasia" / "alturasia_elev_integrity.npy"
PART = "partition_20260924_v17d_alturasia"
FIELD = "uplift_field_20260929_v1_alturasia"

d = M.load_candidate(SLUG, ELEV, PART, FIELD)
cls, elev, dy, dx, F = d["cls"], d["elev"], d["dy"], d["dx"], d["field"]
upl_type = F["upl_type"]; upl_group = F["upl_group"]

for gi, label in [(25033, "island 25033"), (25032, "island 25032"), (40001, "lone-cluster upland 40001")]:
    m = upl_group == gi
    print(f"\n{label}: group px count = {m.sum()}, upl_type values present = {np.unique(upl_type[m])}")
    if m.any():
        ys, xs = np.nonzero(m)
        print("  bbox y:", ys.min(), ys.max(), "x:", xs.min(), xs.max())
        cy, cx = ndimage.center_of_mass(m)
        print("  centroid:", cy, cx)
        cls_in_group = cls[m]
        vals, counts = np.unique(cls_in_group, return_counts=True)
        print("  cls histogram in group:", dict(zip(vals.tolist(), counts.tolist())))
