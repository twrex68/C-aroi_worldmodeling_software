"""agent_B2 scratch (D28): one markdown table of the acceptance measures per window and run.
    python table.py <window> <y0> <x0> <K for the peak-fit runs> <run[:K]> [...]      (K after a colon overrides)
Columns: region cells (domain & upl_group >= 40000) and region hills (cls 6): share z >= upl_peak - 5 (the field), share
within 5 m of the driver's own ceiling (report), interior pinned (region_m >= 0.5, within 5 m of own ceiling), mean rel_err
(group-level, report: max over type-2 groups; pooled for the hills), e99, 5-cell relief p10/p50/p90 (record in the header),
p50 ratio to the record, runtime."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
w, y0, x0, K0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
s = (slice(y0, y0 + 450), slice(x0, x0 + 450))
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); ug = F["upl_group"][s]; rm = F["region_m"][s]
cls = P["cls"][s]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
r5 = lambda z: ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
R5r = r5(zr)
rows = []
for spec in sys.argv[5:]:
    r, K = (spec.split(":")[0], float(spec.split(":")[1])) if ":" in spec else (spec, K0)
    d = SP / "runs" / r
    z = np.load(d / "ela_tarem_lem.npy").astype(np.float64)
    dom = np.load(d / "ela_tarem_lem_domain.npy")
    rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
    upf = rep.get("upland_peak_fit_v21") or {}
    pk = bool(upf.get("enabled"))
    cap = tm + K * (tp - tm) if pk else tp
    reg = dom & (ug >= 40000); rh = reg & (cls == 6)
    R5 = r5(z)
    out = [r, f"{rep['seconds']['total']:.0f}"]
    for m in (reg, rh):
        mg = np.maximum(tp - tm, 1e-3); ab = m & (z > tm)
        w5 = (z[m] >= tp[m] - 5).mean()
        own = ((z[m] >= cap[m] - 5) & (z[m] <= cap[m] + 0.01)).mean()
        pin_i = (m & (rm >= 0.5) & (z >= cap - 5) & (z <= cap + 0.01)).sum() / m.sum()
        e99 = np.percentile(((z - tm) / mg)[ab], 99)
        if m is reg:
            fin = upf.get("final") or {}
            grp = [g for g in (fin.get("groups") or []) if g["group"] >= 40000]
            rel = max(g["mean_rel_err"] for g in grp) if grp else abs(z[m].mean() - tm[m].mean()) / tm[m].mean()
        else:
            rel = abs(z[m].mean() - tm[m].mean()) / tm[m].mean()
        q = [np.percentile(R5[m], p) for p in (10, 50, 90)]
        out += [f"{w5:.3f}", f"{own:.3f}", f"{pin_i:.3f}", f"{rel:.4f}", f"{e99:.2f}", "/".join(f"{v:.0f}" for v in q), f"{q[1] / np.percentile(R5r[m], 50):.2f}"]
    rows.append(out)
regm = (ug >= 40000) & np.load(SP / "runs" / sys.argv[5].split(":")[0] / "ela_tarem_lem_domain.npy")
rhm = regm & (cls == 6)
print(f"### {w} (y0 {y0} x0 {x0}, 450x450): region px {int(regm.sum())}, region hills {int(rhm.sum())}; record relief5 p10/50/90 region "
      f"{'/'.join(f'{np.percentile(R5r[regm], p):.0f}' for p in (10, 50, 90))}, hills {'/'.join(f'{np.percentile(R5r[rhm], p):.0f}' for p in (10, 50, 90))}; "
      f"record z >= upl_peak - 5: region {(zr[regm] >= tp[regm] - 5).mean():.3f}, hills {(zr[rhm] >= tp[rhm] - 5).mean():.3f}")
hdr = ["run", "s", "R w5peak", "R own", "R pin-int", "R relerr", "R e99", "R rel5", "R x rec", "H w5peak", "H own", "H pin-int", "H relerr", "H e99", "H rel5", "H x rec"]
print("| " + " | ".join(hdr) + " |")
print("|" + "---|" * len(hdr))
for o in rows:
    print("| " + " | ".join(o) + " |")
