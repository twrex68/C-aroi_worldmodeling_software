import json
import numpy as np
from pathlib import Path
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
P = np.load(RF / "partition_20260920_v3/lp_partition.npz")
cls, lake, vid, cid = P["cls"], P["lake_id"], P["valley_id"], P["corridor_id"]
ys, xs = np.nonzero(cls == 10)
cy, cx, R = ys.mean(), xs.mean(), 417.0
names = {0: "ocean", 1: "fjord", 2: "lake", 3: "channel", 4: "range", 5: "lone", 6: "hill", 7: "pass_auth", 8: "valley",
         9: "pass_corr", 10: "rift", 11: "margin", 12: "plain"}
Y, X = np.mgrid[int(cy - R - 200):int(cy + R + 200), int(cx - R - 200):int(cx + R + 200)]
r = np.hypot(Y - cy, X - cx)
for B in (80, 120, 160):
    band = np.abs(r - R) < B
    c = cls[Y[band], X[band]]
    u, n = np.unique(c, return_counts=True)
    print(f"band +/-{B} px:", {names[int(k)]: f"{100*v/n.sum():.1f}%" for k, v in zip(u, n)},
          "| lake px", int((lake[Y[band], X[band]] > 0).sum()))
j = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json").read_text(encoding="utf-8"))
for c_ in j["craters"]:
    cyx = c_["center_yx"]
    print(f"  crater {c_['name']}: r from centre {np.hypot(cyx[0]-cy, cyx[1]-cx):.0f} px")
print("centre", round(cy, 1), round(cx, 1))
