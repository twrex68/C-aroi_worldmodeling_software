import json
import numpy as np
from pathlib import Path
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
P = np.load(RF / "partition_20260920_v3/ela_tarem_partition.npz")
land, lake, cls = P["land_final"].astype(bool), P["lake_id"], P["cls"]
z = np.load(RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy", mmap_mode="r")
print("lake px:", int((lake > 0).sum()), " lake&land:", int(((lake > 0) & land).sum()), " lake&~land:", int(((lake > 0) & ~land).sum()))
for i in np.unique(lake[lake > 0]):
    m = lake == i
    print(f"  lake {i}: px {int(m.sum())}  z min/max {float(z[m].min()):.1f}/{float(z[m].max()):.1f}")
print("cls values:", np.unique(cls))
meta = str(P["_meta"])
print("meta head:", meta[:1500])
edge = np.zeros_like(land); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
print("land on raster border px:", int((land & edge).sum()))
print("land below 0 m:", int((land & (z < 0)).sum()), "  ocean above 0:", int((~land & (z > 0)).sum()))
g = json.loads((RF / "drainage_graph_20260921_v2/ela_tarem_graph.json").read_text(encoding="utf-8"))
print("graph keys:", list(g.keys()))
print("nodes:", [(n.get("id"), n.get("kind"), n.get("level_m")) for n in g["nodes"]][:10])
for e in g["edges"]:
    print("edge:", {k: (v if k != "course_yx" else f"{len(v)} pts, first {v[0]}, last {v[-1]}") for k, v in e.items()})
print("ports:", g["ports"])
