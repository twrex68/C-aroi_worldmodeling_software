import json, sys
import numpy as np
from pathlib import Path
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
from c1_l8_route_sheet_v3 import raster_course
RF = S.parent / "intermediates/rf1"
z = np.load(RF / "l8_routing_20260923_v3_p3/ela_tarem_l8.npz")
F = z["F_filled"]; Q = z["Q_ann_m3s"]
zr = np.load(RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy")
land = np.load(RF / "partition_20260920_v3/ela_tarem_partition.npz")["land_final"].astype(bool)
g = json.loads((RF / "drainage_graph_20260921_v2/ela_tarem_graph.json").read_text(encoding="utf-8"))
e = g["edges"][0]
px = raster_course(e["course_yx"], *zr.shape)
L = len(px)
print("course px", L, "src/dst levels", e["src_level_m"], e["dst_level_m"])
bad = 0
for k, (y, x) in enumerate(px):
    prof = e["src_level_m"] + (e["dst_level_m"] - e["src_level_m"]) * k / (L - 1) - 5
    if k % 60 == 0 or k > L - 6 or not land[y, x]:
        print(f"  k {k:4d} ({y},{x}) land {land[y,x]} z {zr[y,x]:8.1f} prof {prof:7.1f} F {F[y,x]:8.1f} Q {Q[y,x]:8.1f}")
    if not land[y, x]:
        bad += 1
y, x = px[-1]
win = land[y - 3:y + 4, x - 3:x + 4]
print("non-land course px:", bad, "; ocean within 3 px of course end:", int((~win).sum()))
# 8-connectivity of the course
gaps = [(k, px[k], px[k + 1]) for k in range(L - 1) if max(abs(px[k][0] - px[k + 1][0]), abs(px[k][1] - px[k + 1][1])) > 1]
print("connectivity gaps:", gaps[:5])
