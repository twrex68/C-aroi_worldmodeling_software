import json
import numpy as np
from pathlib import Path
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
z = np.load(RF / "l8_routing_20260923_v3_p3/ela_tarem_l8.npz")
Q, rcv, dk = z["Q_ann_m3s"].ravel(), z["rcv"], z["dest_kind"].ravel()
H, W = z["Q_ann_m3s"].shape
lk = np.load(RF / "partition_20260920_v3/ela_tarem_partition.npz")["lake_id"].ravel()
F = z["F_filled"].ravel()
zr = np.load(RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy").ravel()
L = np.nonzero(lk == 1)[0]
r = rcv[L]
out = L[(r >= 0) & (lk[np.maximum(r, 0)] != 1)]
print("lake-1 px whose receiver is outside the lake:", out.size)
for i in out[:10]:
    j = rcv[i]
    print("  ", divmod(int(i), W), "->", divmod(int(j), W), "Q", round(float(Q[i])), "F", round(float(F[i]), 1), "->F", round(float(F[j]), 1),
          "z", round(float(zr[j]), 1), "dest_kind", int(dk[j]))
big = out[np.argmax(Q[out])] if out.size else None
if big is not None:
    path = [int(big)]
    for _ in range(20000):
        nx = rcv[path[-1]]
        if nx < 0:
            break
        path.append(int(nx))
    print("main exit", divmod(int(big), W), "path len", len(path), "end", divmod(path[-1], W), "end rcv", rcv[path[-1]],
          "Q end", round(float(Q[path[-1]])), "z end", round(float(zr[path[-1]]), 1))
g = json.loads((RF / "drainage_graph_20260921_v2/ela_tarem_graph.json").read_text(encoding="utf-8"))
print("port yx", g["ports"][0]["yx"], "course start", g["edges"][0]["course_yx"][0])
