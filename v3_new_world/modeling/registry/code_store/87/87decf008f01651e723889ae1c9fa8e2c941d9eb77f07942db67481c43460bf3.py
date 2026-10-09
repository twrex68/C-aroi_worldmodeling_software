"""agent_B2 scratch: inspect the ET v5 field inside candidate windows (counts of region / hill cells, groups, types)."""
import sys
from pathlib import Path
import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
print("field keys", F.files)
cls = P["cls"]
rid = F["region_id"]; ut = F["upl_type"]; ug = F["upl_group"]
print("region ids", np.unique(rid)[:50])
for win in sys.argv[1:]:
    y0, x0, h, w = [int(v) for v in win.split(",")]
    s = (slice(y0, y0 + h), slice(x0, x0 + w))
    c = cls[s]; r = rid[s]; t = ut[s]; g = ug[s]
    print(f"== window {y0},{x0},{h},{w}")
    print(" cls counts", {int(k): int(v) for k, v in zip(*np.unique(c, return_counts=True))})
    print(" region_id counts", {int(k): int(v) for k, v in zip(*np.unique(r, return_counts=True))})
    print(" upl_type counts", {int(k): int(v) for k, v in zip(*np.unique(t, return_counts=True))})
    gs, gc = np.unique(g[t > 0], return_counts=True)
    print(" upl_group counts", {int(k): int(v) for k, v in zip(gs, gc)})
    reg = g >= 40000
    print(" region cells", int(reg.sum()), "region hills", int((reg & (c == 6)).sum()))
    for cc in np.unique(c[reg]):
        print("   cls", int(cc), int((reg & (c == cc)).sum()))
    um = F["upl_mean"][s]; up = F["upl_peak"][s]
    E = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[s]
    if reg.any():
        print(" mean-rec p50", round(float(np.median((um - E)[reg])), 1), "peak-mean p10/50/90", [round(float(np.percentile((up - um)[reg], q)), 1) for q in (10, 50, 90)])
