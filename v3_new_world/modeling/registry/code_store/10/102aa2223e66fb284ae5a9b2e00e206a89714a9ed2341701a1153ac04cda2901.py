"""agent_B2 scratch (D28): the share within 5 m of the field's upl_peak by peak-margin class (tp - tm), per run.
    python diag_margin.py <y0> <x0> <run> [<run> ...]"""
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
y0, x0 = int(sys.argv[1]), int(sys.argv[2])
s = (slice(y0, y0 + 450), slice(x0, x0 + 450))
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); ug = F["upl_group"][s]
rm = F["region_m"][s]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
mg = tp - tm
bins = ((0, 10), (10, 25), (25, 50), (50, 100), (100, 200), (200, 1e9))
for r in sys.argv[3:]:
    z = np.load(SP / "runs" / r / "ela_tarem_lem.npy").astype(np.float64)
    dom = np.load(SP / "runs" / r / "ela_tarem_lem_domain.npy")
    reg = dom & (ug >= 40000)
    w5 = z >= tp - 5
    tot = []
    for lo, hi in bins:
        k = reg & (mg >= lo) & (mg < hi)
        tot.append(f"[{lo:g},{hi:g}): {k.sum() / reg.sum():.3f} of cells, w5 {w5[k].mean():.3f} (contrib {(w5 & k).sum() / reg.sum():.3f}), region_m p50 {np.median(rm[k]):.2f}")
    print(r, "w5 total", round(float(w5[reg].mean()), 4))
    for t in tot:
        print("   ", t)
