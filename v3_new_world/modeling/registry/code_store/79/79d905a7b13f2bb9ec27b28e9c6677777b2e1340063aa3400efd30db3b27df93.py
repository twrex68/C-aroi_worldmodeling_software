"""agent_B2 scratch (D28): who are the cells still within 5 m of the driver's ceiling (cap' = tm + K (tp - tm)) --
region_m, margin, the final minus record, the 5-cell relief (final / record), and the share on the region fringe.
    python diag_pinned.py <y0> <x0> <K> <run> [<run> ...]"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
y0, x0, K = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
s = (slice(y0, y0 + 450), slice(x0, x0 + 450))
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); ug = F["upl_group"][s]; rm = F["region_m"][s]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
r5 = lambda z: ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
for r in sys.argv[4:]:
    z = np.load(SP / "runs" / r / "ela_tarem_lem.npy").astype(np.float64)
    dom = np.load(SP / "runs" / r / "ela_tarem_lem_domain.npy")
    reg = dom & (ug >= 40000)
    cap = tp if ("v20" in r or "null" in r or r.endswith("v21uh")) else tm + K * (tp - tm)
    pin = reg & (z >= cap - 5.0) & (z <= cap + 0.01)
    fr = pin & (rm < 0.5)
    print(f"{r}: pinned {pin.sum() / reg.sum():.4f} of region px ({int(pin.sum())}); of them region_m < 0.5: {fr.sum() / max(pin.sum(), 1):.3f}; "
          f"region_m p50 {np.median(rm[pin]) if pin.any() else None}; margin p50 {np.median((tp - tm)[pin]) if pin.any() else None}; "
          f"final - record p50 {np.median((z - zr)[pin]) if pin.any() else None}; relief5 final p50 {np.median(r5(z)[pin]) if pin.any() else None} "
          f"record p50 {np.median(r5(zr)[pin]) if pin.any() else None}; pinned with region_m >= 0.5: {(pin & (rm >= 0.5)).sum() / reg.sum():.4f} of region px")
