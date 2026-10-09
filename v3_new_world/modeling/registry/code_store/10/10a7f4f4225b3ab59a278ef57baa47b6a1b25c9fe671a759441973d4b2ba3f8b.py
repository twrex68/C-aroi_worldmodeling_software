"""agent_E scratch: find 400x400 calibration windows inside LP regions (most region cells of the target group; report
hills, other groups, ranges, lones, water, and the region cells' mean rise / peak margin)."""
import json
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(RF / "uplift_field_20260926_v6_lp" / "lp_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
T = json.loads((RF / "uplift_field_20260926_v6_lp" / "lp_uplift_table.json").read_text(encoding="utf-8"))
ug = F["upl_group"]; ut = F["upl_type"]; cls = P["cls"]; rid = F["region_id"]
tm = F["upl_mean"]; tp = F["upl_peak"]
zr = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy", mmap_mode="r")
S = 400
STRIDE = 20


def integral(m):
    c = np.zeros((m.shape[0] + 1, m.shape[1] + 1), np.int64)
    c[1:, 1:] = np.cumsum(np.cumsum(m.astype(np.int64), 0), 1)
    return c


def box(c, y0, x0):
    return c[y0 + S, x0 + S] - c[y0, x0 + S] - c[y0 + S, x0] + c[y0, x0]


H, W = ug.shape
for r in T["uplands_v9"]["regions_v16"]["regions"]:
    if r["region"] not in ("LP-5", "LP-8", "LP-2", "LP-6", "LP-4", "LP-7"):
        continue
    g = r["upl_group"]
    reg = (ug == g) & (ut == 2)
    ci = integral(reg); ch = integral(reg & (cls == 6)); cr = integral(cls == 4); cw = integral(np.isin(cls, (0, 1, 2)))
    co = integral((ut > 0) & ~reg)
    y0b, y1b, x0b, x1b = r["bbox_yyxx"]
    best = []
    for y0 in range(max(0, y0b), min(H - S, y1b - S) + 1, STRIDE):
        for x0 in range(max(0, x0b), min(W - S, x1b - S) + 1, STRIDE):
            n = box(ci, y0, x0)
            best.append((n, y0, x0))
    best.sort(reverse=True)
    print(r["region"], r["kind"], "group", g, "cells", r["cells"])
    shown = 0
    for n, y0, x0 in best[:400]:
        if shown >= 4:
            break
        s = (slice(y0, y0 + S), slice(x0, x0 + S))
        m = reg[s]
        rise = (tm[s] - zr[s])[m]; marg = (tp[s] - tm[s])[m]
        print(f"  win {y0} {x0}: region {n} ({n / S / S:.2f}), hills {box(ch, y0, x0)}, other upl {box(co, y0, x0)}, range {box(cr, y0, x0)}, water {box(cw, y0, x0)}, "
              f"rise p50 {np.median(rise):.0f} p90 {np.percentile(rise, 90):.0f}, margin p50 {np.median(marg):.0f}, rec mean {float(zr[s][m].mean()):.0f}")
        shown += 1
