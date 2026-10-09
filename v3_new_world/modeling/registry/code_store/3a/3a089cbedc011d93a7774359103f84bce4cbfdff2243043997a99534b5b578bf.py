"""Agent M scratch: an island's Stage D plateau against its contract class (candidate vs rebuild).
usage: python measure_island.py <slug> <partition> <body> <class_m> <cover_target> <cand field> <cand lem> <new field> <new lem>"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug, part, body, cls_m, cov = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
P = np.load(RF / part / f"{slug}_partition.npz")
cls, lake_id = P["cls"], P["lake_id"]
land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
lab, n = ndimage.label(land, np.ones((3, 3), bool))
m = lab == body
sl = ndimage.find_objects(m.astype(np.int32))[0]
mm = m[sl]
print(f"{slug} body {body}: {int(mm.sum())} cells, bbox {[sl[0].start, sl[0].stop, sl[1].start, sl[1].stop]}; class {cls_m:.0f} m, band [0.85, 1.0] x class = "
      f"{0.85 * cls_m:.0f}..{cls_m:.0f} m (+-3% jitter on the top), cover target {cov}")
for lab_, fdir, ldir in (("candidate", sys.argv[6], sys.argv[7]), ("rebuild", sys.argv[8], sys.argv[9])):
    F = np.load(Path(fdir) / f"{slug}_uplift_field.npz")
    up = F["upl_peak"][sl][mm].astype(np.float64); um = F["upl_mean"][sl][mm].astype(np.float64); ty = F["upl_type"][sl][mm]; gr = F["upl_group"][sl][mm]
    z = np.load(Path(ldir) / f"{slug}_lem.npy", mmap_mode="r")[sl][mm].astype(np.float64)
    L = float(up.max())
    core = um >= 0.9 * float(um.max())
    q = np.percentile(z, [50, 75, 90, 95, 99])
    print(f"  {lab_}: type {sorted(set(ty.tolist()))} group {sorted(set(gr.tolist()))}; field level (max upl_peak) {L:.1f} m; upl_mean max {um.max():.1f}")
    print(f"     Stage D heights: max {z.max():.1f}, p99 {q[4]:.1f}, p95 {q[3]:.1f}, p90 {q[2]:.1f}, p75 {q[1]:.1f}, p50 {q[0]:.1f} m")
    print(f"     the designed core (upl_mean >= 0.9 max; {core.mean():.3f} of the island): heights p10/p50/p90 "
          f"{np.percentile(z[core], 10):.1f}/{np.percentile(z[core], 50):.1f}/{np.percentile(z[core], 90):.1f} m")
    for thr in (0.85 * cls_m, 0.7 * cls_m, 0.5 * cls_m):
        print(f"     share of the island >= {thr:.0f} m: {(z >= thr).mean():.3f}")
