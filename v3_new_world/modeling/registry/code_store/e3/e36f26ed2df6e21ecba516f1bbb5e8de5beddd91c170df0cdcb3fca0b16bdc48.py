"""agent_G2 (read-only): KT-1's final surface against its target: the residual z - upl_mean by the target rise (upl_mean -
record start) bins, and the share above the ruled / widened peak, for full-sheet runs.
    python kt1_resid.py label=dir ..."""
import sys
from pathlib import Path
import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
ug = F["upl_group"]; ut = F["upl_type"]
cls = np.load(RF / "partition_20260924_v17d_kal_torith/kal_torith_partition.npz")["cls"]
for p in sys.argv[1:]:
    lab, d = p.rsplit("=", 1); d = Path(d)
    dom = np.load(d / "kal_torith_lem_domain.npy"); z = np.load(d / "kal_torith_lem.npy", mmap_mode="r")
    sel = dom & (ut == 2) & (ug == 40001)
    zz = np.asarray(z)[sel].astype(np.float64); tm = F["upl_mean"][sel].astype(np.float64); tp = F["upl_peak"][sel].astype(np.float64)
    zs = F["z_start"][sel].astype(np.float64); rise = tm - zs; r_ = zz - tm
    out = []
    for lo, hi in ((-1e9, 5), (5, 20), (20, 50), (50, 150), (150, 1e9)):
        m = (rise >= lo) & (rise < hi)
        if m.any():
            out.append(f"rise[{lo:g},{hi:g}) n={int(m.sum())} resid p10/50/90 {np.percentile(r_[m], 10):.0f}/{np.percentile(r_[m], 50):.0f}/{np.percentile(r_[m], 90):.0f}")
    print(lab, f"mean z {zz.mean():.1f} target {tm.mean():.1f}; above ruled peak {np.mean(zz > tp + 0.01):.3f}; above peak' {np.mean(zz > np.maximum(tp, tm + 150) + 0.01):.4f}")
    for o in out:
        print("   ", o)
