import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
control = json.loads((RET / "controls" / "control_LPF-b1_full.json").read_text(encoding="utf-8"))
step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
authored = [f for f in control["features"] if f.get("tier") == "authored_stroke"]

# all authored endpoints as one array
pts = []
for f in authored:
    poly = f["centreline_native"]
    pts.append((poly[0]["y"], poly[0]["x"], f["id"], "start"))
    pts.append((poly[-1]["y"], poly[-1]["x"], f["id"], "end"))
pts_arr = np.array([(p[0], p[1]) for p in pts])

ch_lab, ch_n = ndimage.label(cls == 3, structure=np.ones((3, 3), int))
print(f"n channel components: {ch_n}")
best_overall = (np.inf, None)
for i in range(1, ch_n + 1):
    ys, xs = np.nonzero(ch_lab == i)
    cy, cx = ys.mean(), xs.mean()
    d = np.hypot(pts_arr[:, 0] - cy, pts_arr[:, 1] - cx) * step_km
    dmin = d.min()
    j = int(np.argmin(d))
    if dmin < best_overall[0]:
        best_overall = (dmin, i)
    if dmin < 200:  # only print close ones
        print(f"  channel {i} (size={len(ys)}, centroid y={cy:.0f},x={cx:.0f}): closest authored endpoint "
              f"{pts[j][2]}/{pts[j][3]} at {dmin:.2f} km")
print("\nBEST OVERALL:", best_overall)

# also print the authored strokes window vs lake1/channel locations for context
print("\ncontrol window:", control["window"])
lake_id_arr = part["lake_id"]
lake1 = lake_id_arr == 1
ys1, xs1 = np.nonzero(lake1)
print("lake1 bbox: y", ys1.min(), ys1.max(), "x", xs1.min(), xs1.max())
print("authored endpoints bbox: y", pts_arr[:, 0].min(), pts_arr[:, 0].max(), "x", pts_arr[:, 1].min(), pts_arr[:, 1].max())
