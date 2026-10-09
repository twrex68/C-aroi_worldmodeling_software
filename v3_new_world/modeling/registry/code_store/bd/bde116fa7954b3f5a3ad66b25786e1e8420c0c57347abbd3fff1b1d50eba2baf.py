"""agent_B2 scratch (D28 diagnosis): where the normalised excess e = (z_fit - tm) / (tp - tm) of the mean fit (before any
knee) is large -- by the peak margin (tp - tm) class and by the cell's headroom (tp - start).

    python diag_e.py <window> <y0> <x0> <run> <scale>
(scale = the report's uplands_v10 scale p50; the window's type-2 groups share it when spread)"""
import json
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
w, y0, x0, run = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
s = (slice(y0, y0 + 450), slice(x0, x0 + 450))
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); zs = F["z_start"][s].astype(np.float64)
ut = F["upl_type"][s]; ug = F["upl_group"][s]
d = SP / "runs" / run
raw = np.load(d / "ela_tarem_lem_raw.npy").astype(np.float64)
dom = np.load(d / "ela_tarem_lem_domain.npy")
rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
sc = float(sys.argv[5]) if len(sys.argv) > 5 else rep["uplands_v10"]["lone_cluster"]["scale_p10_p50_p90"][1]
m = dom & (ut == 2)
zf = zs + np.maximum(raw - zs, 0.0) * sc + np.minimum(raw - zs, 0.0)
mg = np.maximum(tp - tm, 1e-3)
e = (zf - tm) / mg
ab = m & (zf > tm)
print(f"{w} {run}: scale {sc}; type-2 px {int(m.sum())}, above-mean {int(ab.sum())} ({ab.sum() / m.sum():.3f}); e99 {np.percentile(e[ab], 99):.2f}, e90 {np.percentile(e[ab], 90):.2f}, e50 {np.percentile(e[ab], 50):.2f}")
print(" margin tp-tm p10/50/90", [round(float(np.percentile(mg[m], q)), 1) for q in (10, 50, 90)], " headroom tp-zs p10/50/90", [round(float(np.percentile((tp - zs)[m], q)), 1) for q in (10, 50, 90)],
      " fit excess z-tm (above) p50/90/99", [round(float(np.percentile((zf - tm)[ab], q)), 1) for q in (50, 90, 99)])
for lo, hi in ((0, 10), (10, 25), (25, 50), (50, 100), (100, 200), (200, 500), (500, 5000)):
    k = ab & (mg >= lo) & (mg < hi)
    kk = m & (mg >= lo) & (mg < hi)
    if kk.sum() == 0:
        continue
    print(f"  margin [{lo},{hi}) m: cells {int(kk.sum()):6d} ({kk.sum() / m.sum():.3f}), above-mean {int(k.sum()):6d}; e p50/p90/p99 "
          f"{[round(float(np.percentile(e[k], q)), 2) for q in (50, 90, 99)] if k.sum() > 10 else None}; excess p50/p90 "
          f"{[round(float(np.percentile((zf - tm)[k], q)), 1) for q in (50, 90)] if k.sum() > 10 else None}; raw-zs p50 {np.median((raw - zs)[kk]):.0f}")
# group view
for g in np.unique(ug[m]):
    k = ab & (ug == g)
    print(f"  group {g}: px {int((m & (ug == g)).sum())}, e99 {np.percentile(e[k], 99):.2f}, e99 margin>=25 m {np.percentile(e[k & (mg >= 25)], 99) if (k & (mg >= 25)).sum() > 10 else None}")
