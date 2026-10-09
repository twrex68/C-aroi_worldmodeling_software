"""Scratch (no generation): where does the Carrand (LP lake 1) naturally spill to the sea on the approved
v15 terrain? Priority flood from the sea over LP land with lakes flat at their ruled levels and NO gates;
the first-visited lake-1 pixel is where the flood enters it = its lowest outlet. Trace outward (the flood
parent chain back to the sea) to get the spill path, saddle height and the sea mouth."""
import json, sys
from pathlib import Path
import numpy as np
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_native_geom_v1 as G
import cearoi_route_v2 as RT
RF = S.parent / "intermediates/rf1"
nt = G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
P = np.load(RF / "partition_20260920_v3/lp_partition.npz")
land, lake = P["land_final"].astype(bool), P["lake_id"]
z = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy").astype(np.float64)
rc = json.loads((RF / "final_rechecks_20260921_v1.json").read_text(encoding="utf-8"))["sheets"]["lp"]["lake_levels_m"]
for k, v in rc.items():
    z[lake == int(k)] = float(v)
H, W = z.shape
outl = RT.outlets(land)
nog = np.zeros_like(land)
F, parent, order, seen = RT.priority_flood(z, land, outl, nog, nog)
rank = np.full(H * W, -1, np.int64); rank[order] = np.arange(order.size)
for lid in (1, 3):
    L = np.nonzero((lake == lid).ravel())[0]
    e = L[np.argmin(rank[L])]
    path = [int(e)]
    while parent[path[-1]] >= 0:
        path.append(int(parent[path[-1]]))
    pz = z.ravel()[path]
    py, px = np.array(path) // W, np.array(path) % W
    la, lo = nt.latlon(py.astype(float), px.astype(float))
    dy, dx = nt.mean_step_km()
    length = float(np.hypot(np.diff(py) * dy, np.diff(px) * dx).sum())
    k_sad = int(np.argmax(pz))
    print(f"lake {lid} (level {rc[str(lid)]} m): spill entry yx {divmod(int(e), W)} lat/lon {la[0]:.2f},{lo[0]:.2f}; "
          f"saddle {pz.max():.0f} m at yx ({py[k_sad]},{px[k_sad]}) lat/lon {la[k_sad]:.2f},{lo[k_sad]:.2f}; "
          f"sea mouth yx ({py[-1]},{px[-1]}) lat/lon {la[-1]:.2f},{lo[-1]:.2f}; path {length:.0f} km; F at lake {F[e]:.0f} m")
