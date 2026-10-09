import json
import numpy as np
from pathlib import Path
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
G = RF / "l8_routing_20260923_v14_r6_lp"
z = np.load(G / "lp_l8.npz")
rcv, Q, res, br = z["rcv"], z["Q_ann_m3s"].ravel(), z["reservoir"].ravel(), z["breached"].ravel()
H, W = z["Q_ann_m3s"].shape
rep = json.loads((G / "lp_l8_report.json").read_text(encoding="utf-8"))
for f in rep["riftlands_falls_r80_3"]:
    cy, cx = f["capture_yx"]
    i = cy * W + cx
    path = [i]
    for _ in range(3000):
        r = rcv[path[-1]]
        if r < 0:
            break
        path.append(int(r))
    end = path[-1]
    dist = [(p // W - cy, p % W - cx) for p in path[:6]]
    inres = [int(res[p]) for p in path[:40] if res[p] > 0]
    print(f"site {f['site']}: capture {f['capture_yx']} Q {Q[i]:.1f}; path {len(path)} px -> end {divmod(end, W)} rcv {rcv[end]} Q {Q[end]:.1f}; "
          f"reservoirs on first 40 steps: {sorted(set(inres))[:5]}; breached {bool(br[path[:40]].any())}")
