"""agent_B2 scratch (D28): the ET v5 field's type-2 groups on the whole sheet (in the v6 run's domain): px, headroom
(upl_peak - record) p10/p50/p90, peak margin p50, and the B1 multiplier medians for HREF 2000 / 1000 (UMIN 0.05), plus the
v6 run's final share within 5 m of upl_peak per group (the D28 reading)."""
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
ut = F["upl_type"]; ug = F["upl_group"]; tp = F["upl_peak"]; tm = F["upl_mean"]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")
R = RF / "mountain_lem_20260926_v6_ela_tarem"
dom = np.load(R / "ela_tarem_lem_domain.npy"); z = np.load(R / "ela_tarem_lem.npy", mmap_mode="r")
m = dom & (ut == 2)
g = ug[m]; hr = (tp[m] - zr[m]).astype(np.float64); mg = (tp[m] - tm[m]).astype(np.float64)
w5 = (np.asarray(z[m]) >= tp[m] - 5.0)
print("type-2 px", int(m.sum()), "groups", len(np.unique(g)))
for gv in np.unique(g):
    k = g == gv
    if k.sum() < 500:
        continue
    print(f" group {gv}: px {int(k.sum()):8d} headroom p10/50/90 {[round(float(np.percentile(hr[k], q))) for q in (10, 50, 90)]} margin p50 {np.median(mg[k]):6.0f} "
          f"margin<25 {np.mean(mg[k] < 25):.2f} mult2000 p50 {np.median(np.clip(hr[k] / 2000, 0.05, 1)):.3f} mult1000 p50 {np.median(np.clip(hr[k] / 1000, 0.05, 1)):.3f} v6 w5peak {w5[k].mean():.3f}")
for lo, hi, nm in ((0, 40000, "lone clusters (<40000)"), (40000, 10 ** 9, "regions (>=40000)")):
    k = (g >= lo) & (g < hi)
    if k.any():
        print(nm, int(k.sum()), "margin<10", round(float(np.mean(mg[k] < 10)), 3), "margin<25", round(float(np.mean(mg[k] < 25)), 3), "v6 w5peak", round(float(w5[k].mean()), 3))
