"""agent_G2 (read-only): Kal Torith full-sheet v30 rollout vs v31 runs: KT-1 relief (5-cell, 13-cell ~9 km) over its plain /
hill cells, closed depressions (E5.fill_epsilon, outlets = sheet border + water) over the range cells and the KT-1 cells,
the range cells' smooth share.  python fullsheet_cmp.py label=dir ..."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_erosion_v6 as E5  # noqa: E402
RF = SCRIPTS.parent / "intermediates/rf1"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
cls = np.load(RF / "partition_20260924_v17d_kal_torith/kal_torith_partition.npz")["cls"]
kt1 = (F["upl_type"] == 2) & (F["upl_group"] == 40001)
outl = np.isin(cls, (0, 1, 2)).copy(); outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
H, W = cls.shape
for p in sys.argv[1:]:
    lab, d = p.rsplit("=", 1); d = Path(d)
    z = np.load(d / "kal_torith_lem.npy").astype(np.float64); dom = np.load(d / "kal_torith_lem_domain.npy")
    r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
    r13 = ndimage.maximum_filter(z, 13) - ndimage.minimum_filter(z, 13)
    g = dom & kt1; pl = g & ~np.isin(cls, (4, 5, 6, 11)); hl = g & (cls == 6); rg = dom & (cls == 4)
    zf = np.asarray(E5.fill_epsilon(z.copy(), np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    dep = zf - z
    print(f"{lab:14s} KT-1 plain relief5 p50 {np.median(r5[pl]):.1f} 9km {np.median(r13[pl]):.1f} smooth {np.mean(r5[pl] < 10):.3f} | hills 5c {np.median(r5[hl]):.1f} 9km {np.median(r13[hl]):.1f} "
          f"| pits>1m KT-1 {np.mean(dep[g] > 1):.4f} ranges {np.mean(dep[rg] > 1):.4f} (p99 range {np.percentile(dep[rg], 99):.1f} m) | range smooth {np.mean(r5[rg] < 10):.4f}", flush=True)
