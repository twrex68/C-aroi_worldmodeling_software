import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_native_geom_v1 as G
RF = S.parent / "intermediates/rf1"
nt = G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
P = np.load(RF / "partition_20260920_v3/lp_partition.npz")
land, lake, cls = P["land_final"].astype(bool), P["lake_id"], P["cls"]
z = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")
H, W = land.shape
c0, cy, cx = nt.lat_affine()
# lat/lon over a coarse lattice to locate the falls box
ys, xs = np.mgrid[0:H:8, 0:W:8]
la, lo = nt.latlon(ys.astype(float), xs.astype(float))
box = (la >= 41.5) & (la <= 44.3) & (lo >= 51.9) & (lo <= 53.1)
print("falls box lattice pts:", int(box.sum()), " native y range", ys[box].min() if box.any() else None, ys[box].max() if box.any() else None,
      " x range", xs[box].min() if box.any() else None, xs[box].max() if box.any() else None)
if box.any():
    by, bx = ys[box], xs[box]
    print("  land in box:", float(land[by, bx].mean()), " lake-1 in box:", float((lake[by, bx] == 1).mean()),
          " z range", float(np.min(z[by, bx])), float(np.max(z[by, bx])))
    L1 = lake == 1
    d_lake = ndimage.distance_transform_edt(~L1[::8, ::8]) * 8
    d_sea = ndimage.distance_transform_edt(land[::8, ::8]) * 8
    print("  box px distance to Carrand: min", float(d_lake[box].min()), " to sea: min", float(d_sea[box].min()))
print("rift px:", int((cls == 10).sum()), " rift z min/p50", float(np.min(z[cls == 10])) if (cls == 10).any() else None,
      float(np.median(z[cls == 10])) if (cls == 10).any() else None)
print("lake levels / sizes:", {int(i): int((lake == i).sum()) for i in np.unique(lake[lake > 0])})
j = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json").read_text(encoding="utf-8"))
print("v15 json keys:", list(j.keys())[:30])
for k in j:
    if "crater" in k.lower() or "sil" in k.lower():
        print("  ", k, str(j[k])[:600])
print("rf1 crater files:", [p.name for p in RF.glob("*crater*")] + [p.name for p in RF.glob("*sil*")])
