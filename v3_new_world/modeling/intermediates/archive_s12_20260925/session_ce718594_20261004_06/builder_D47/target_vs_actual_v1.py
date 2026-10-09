"""
target_vs_actual_v1.py -- [PROPOSED, builder_D47 scratch] the most direct D47 evidence: inside
each named case's OWN island/region contract footprint (upl_group == gi, i.e. exactly the margin
+ plain cells the producer itself decided to raise -- see lib_moat_v1 "group_cls_histogram"
finding that the footprint never includes the stamp), bin by EDT distance to the stamp (same
landmass only) and compare the FINAL CANDIDATE's actual elevation against the field's own
upl_peak target at that location. This sidesteps coastline/shape confounds entirely: it asks
"does the terrain reach the model's own promised target near the stamp, or only far from it?"
rather than inferring an ad hoc "surrounding level" from neighboring terrain.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
sys.path.insert(0, str(WS))
import lib_moat_v1 as M

SLUG = "alturasia"
d = M.load_candidate(SLUG, M.RF / "drainage_integrity_20261001_c2_alturasia" / "alturasia_elev_integrity.npy",
                      "partition_20260924_v17d_alturasia", "uplift_field_20260929_v1_alturasia")
cls, elev, dy, dx, F = d["cls"], d["elev"], d["dy"], d["dx"], d["field"]
upl_group = F["upl_group"]; upl_peak = F["upl_peak"]; upl_mean = F["upl_mean"]
lab, _ = M.stamp_components(cls, min_px=20)

SITES = [(4, "volcanic range (largest)", 11, 20008), (5, "region upland 40001", 83, 40001),
         (7, "island 25033", 16, 25033), (8, "island 25032", 19, 25032)]

BINS = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 25, 30]
out = {}
for row, name, cid, gi in SITES:
    comp_mask = lab == cid
    gmask = upl_group == gi
    pad = 40  # px, generous crop pad
    ys, xs = np.nonzero(comp_mask | gmask)
    y0, y1 = max(0, ys.min() - pad), min(cls.shape[0], ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(cls.shape[1], xs.max() + pad)
    sub_comp = comp_mask[y0:y1, x0:x1]
    sub_g = gmask[y0:y1, x0:x1]
    sub_elev = elev[y0:y1, x0:x1]
    sub_peak = upl_peak[y0:y1, x0:x1]
    sub_mean = upl_mean[y0:y1, x0:x1]
    dist = ndimage.distance_transform_edt(~sub_comp, sampling=(dy, dx))

    rows_ = []
    for i in range(len(BINS) - 1):
        sel = sub_g & (dist >= BINS[i]) & (dist < BINS[i + 1])
        n = int(sel.sum())
        if n < 5:
            rows_.append(dict(d0=BINS[i], d1=BINS[i + 1], n=n, actual_p50=None, target_peak_p50=None, gap_m=None))
            continue
        a = float(np.median(sub_elev[sel]))
        t = float(np.median(sub_peak[sel]))
        tm = float(np.median(sub_mean[sel]))
        rows_.append(dict(d0=BINS[i], d1=BINS[i + 1], n=n, actual_p50=round(a, 1), target_peak_p50=round(t, 1),
                           target_mean_p50=round(tm, 1), gap_m=round(t - a, 1), gap_mean_m=round(tm - a, 1)))
    out[f"row{row}_{name}"] = rows_
    print(f"\nrow{row} {name}  (contract footprint px={int(gmask.sum())})")
    print(f"  {'dist km':>10} {'n px':>8} {'actual p50':>11} {'upl_peak p50':>13} {'upl_mean p50':>13} {'gap(peak)':>10} {'gap(mean)':>10}")
    for r_ in rows_:
        if r_["actual_p50"] is None:
            print(f"  {r_['d0']:>4}-{r_['d1']:<4} {r_['n']:>8}   (< 5 px, skipped)")
        else:
            print(f"  {r_['d0']:>4}-{r_['d1']:<4} {r_['n']:>8} {r_['actual_p50']:>11.1f} {r_['target_peak_p50']:>13.1f} {r_['target_mean_p50']:>13.1f} {r_['gap_m']:>10.1f} {r_['gap_mean_m']:>10.1f}")

(WS / "target_vs_actual.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
