"""R135 LP lakes note: the author drew LP WITH the lakes visible, so R134 auto-correction does NOT apply here.
Method: check every MERGED LP stroke against the lake mask (partition cls==2). Tiny overshoots (<=5 km penetration
past the shore) MAY be trimmed with a label; anything bigger, or any stroke that TERMINATES at/in a lake (a
possible intended drainage point, R134-like), is FLAGGED ONLY -- no auto-correction, no drainage picks, pending
a ruling.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
OVERSHOOT_TRIM_KM = 5.0  # [PROPOSED, per R135's '<=5 km' example]

merged = json.loads((RET / "merged" / "LP_merged.json").read_text(encoding="utf-8"))
cls = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz", mmap_mode="r")["cls"]
H, W = cls.shape


def water_at(y, x):
    iy = int(round(y)); ix = int(round(x))
    if 0 <= iy < H and 0 <= ix < W:
        return cls[iy, ix] == 2
    return False


def sample_water(poly):
    pts = np.asarray(poly, dtype=np.float64)
    return np.array([water_at(p[0], p[1]) for p in pts])


# mean step for LP (reuse control_lib if available, else approximate from sheet geom)
sys.path.insert(0, str(RET / "code"))
import control_lib as CL
dy, dx, step_km = CL.mean_step_km("lp")

results = []
for colour in ("red", "orange"):
    for c in merged[colour]:
        polys = [("main", c["main_poly_native"])] + [(f"branch{j+1}", b["poly_native"]) for j, b in enumerate(c["branches"])]
        for part_name, poly in polys:
            if len(poly) < 2:
                continue
            w = sample_water(poly)
            if not w.any():
                continue
            idxs = np.nonzero(w)[0]
            first_w, last_w = int(idxs.min()), int(idxs.max())
            at_start, at_end = first_w == 0, last_w == len(poly) - 1
            pts = np.asarray(poly)
            pen_pts = pts[first_w:last_w + 1]
            penetration_km = float(np.sum(np.hypot(np.diff(pen_pts[:, 0]), np.diff(pen_pts[:, 1])))) * step_km if len(pen_pts) > 1 else 0.0
            if at_start and at_end and w.all():
                category = "fully_within_lake"
            elif at_start or at_end:
                category = "terminates_at_lake"
            else:
                category = "crosses_mid"
            action = "FLAG_ONLY"
            if category == "terminates_at_lake" and penetration_km <= OVERSHOOT_TRIM_KM:
                action = "TINY_OVERSHOOT_trim_candidate"
            results.append(dict(colour=colour, component_id=c["component_id"],
                                 source_plate=c.get("source_plate", "?"), part=part_name,
                                 category=category, penetration_km=round(penetration_km, 2), action=action))

print(f"Total LP lake-touching strokes: {len(results)}")
import collections
print("by category:", collections.Counter(r["category"] for r in results))
print("by action:", collections.Counter(r["action"] for r in results))
(RET / "extractions" / "LP_lake_flags.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
print("saved LP_lake_flags.json")
