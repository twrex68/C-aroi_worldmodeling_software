import json
import numpy as np
from pathlib import Path
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\CÃ«aroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
z = np.load(RF / "l8_routing_20260923_v3_p3/ela_tarem_l8.npz")
Q, rcv, res, dk = z["Q_ann_m3s"].ravel(), z["rcv"], z["reservoir"].ravel(), z["dest_kind"].ravel()
F = z["F_filled"].ravel()
zr = np.load(RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy").ravel()
H, W = z["Q_ann_m3s"].shape
# (b) trace ET-61 from the lake-1 port
g = json.loads((RF / "drainage_graph_20260921_v2/ela_tarem_graph.json").read_text(encoding="utf-8"))
e = g["edges"][0]
y, x = [int(round(v)) for v in e["course_yx"][0]]
i = y * W + x
print("port", (y, x), "Q", Q[i], "rcv", rcv[i])
path = [i]
for _ in range(5000):
    r = rcv[path[-1]]
    if r < 0:
        break
    path.append(r)
end = path[-1]
print("path len", len(path), "end", divmod(end, W), "end rcv", rcv[end], "Q end", Q[end], "dest_kind end", dk[end])
qs = Q[path]
drops = np.nonzero(np.diff(qs) < -100)[0]
print("big Q drops along path:", [(int(k), divmod(path[k], W), float(qs[k]), float(qs[k + 1]), int(res[path[k + 1]])) for k in drops[:10]])
print("course end", e["course_yx"][-1], "Q there", Q[int(round(e["course_yx"][-1][0])) * W + int(round(e["course_yx"][-1][1]))])
print("max Q on sheet", Q.max(), "at", divmod(int(Q.argmax()), W), "rcv", rcv[int(Q.argmax())])
# (a) depression size distribution
lab = res[res > 0]
cnt = np.bincount(lab)
sizes = cnt[1:]
sizes = sizes[sizes > 0]
depth = {}
for lo, hi in [(1, 1), (2, 5), (6, 25), (26, 100), (101, 1000), (1001, 10**9)]:
    m = (sizes >= lo) & (sizes <= hi)
    print(f"  depressions {lo:>5}-{hi:<10}: {int(m.sum()):>8,}  px {int(sizes[m].sum()):>10,}")
d = (F - zr)
land = rcv > -3
dd = d[land & (res > 0)]
print("fill depth over reservoir px: p50 %.1f p90 %.1f p99 %.1f max %.1f m" % tuple(np.percentile(dd, [50, 90, 99, 100])))

