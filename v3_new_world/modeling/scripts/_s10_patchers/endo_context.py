import numpy as np
from pathlib import Path
from scipy import ndimage
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
z = np.load(RF / "l8_routing_20260923_v7_p7/ela_tarem_l8.npz")
res, rcv, br = z["reservoir"], z["rcv"], z["breached"]
cls = np.load(RF / "partition_20260920_v3/ela_tarem_partition.npz")["cls"]
lake = np.load(RF / "partition_20260920_v3/ela_tarem_partition.npz")["lake_id"]
H, W = res.shape
term = (rcv.reshape(H, W) == -2)
endo_ids = np.unique(res[term & (res > 0)])
print("endorheic reservoirs:", endo_ids.size)
mtn = np.isin(cls, (4, 5, 6, 7, 8, 9))
dep = np.isin(res, endo_ids)
px_km = 1.76
for R_km in (5, 10, 20):
    it = int(round(R_km / px_km))
    lab_d = ndimage.grey_dilation(np.where(dep, res, 0), size=(2 * it + 1, 2 * it + 1))
    ring = (lab_d > 0) & ~dep & (cls > 0)
    ids = lab_d[ring]
    n = np.bincount(ids, minlength=res.max() + 1)
    m = np.bincount(ids, weights=mtn[ring].astype(float), minlength=res.max() + 1)
    f = (m / np.maximum(n, 1))[endo_ids]
    area = np.bincount(res[dep], minlength=res.max() + 1)[endo_ids] * 3.07
    print(f"R {R_km:>2} km: mountain fraction of surroundings  p10 {np.percentile(f,10):.2f} p50 {np.median(f):.2f} p90 {np.percentile(f,90):.2f}; "
          f"count f>=0.25: {int((f>=0.25).sum())} ({area[f>=0.25].sum()/1e3:.0f}k km2) ; f<0.25: {int((f<0.25).sum())} ({area[f<0.25].sum()/1e3:.0f}k km2)")
area = np.bincount(res[dep], minlength=res.max() + 1)[endo_ids] * 3.07
print("endorheic depression area km2: p50 %.0f p90 %.0f max %.0f" % (np.median(area), np.percentile(area, 90), area.max()))
floor_cls = [np.bincount(cls[res == i], minlength=13).argmax() for i in endo_ids[np.argsort(-area)][:12]]
print("floor class of the 12 largest endorheic depressions:", floor_cls, "areas", np.sort(area)[::-1][:12].round())
