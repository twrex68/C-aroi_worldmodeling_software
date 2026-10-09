"""Fix: the channel course must be the SHORT crossing at the pinch (lake shore -> across the ~6km plain strip ->
sea shore), carrying the full 84.5m lake-to-sea drop as a waterfall -- not a 98km trace along the lake's own edge.
Find the minimal land crossing within the narrows zone: the (lake-boundary point, ocean-boundary point) pair with
the smallest separation, then build a short course of a few points across that gap, sampling the lowest terrain
available between them.
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]
lake1 = lake_id_arr == 1
ocean = cls == 0
step_km = 2.0446

zD = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy").astype(np.float64)
Zy0, Zx0 = 23, 12

# restrict search to the broad narrows zone already identified (avoids a global search)
y0z, y1z, x0z, x1z = 1400, 1750, 4400, 4700
lake1_sub = lake1[y0z:y1z, x0z:x1z]
ocean_sub = ocean[y0z:y1z, x0z:x1z]

# lake1 boundary (lake cells adjacent to non-lake) and ocean boundary (ocean cells adjacent to non-ocean) in this window
lake1_boundary = lake1_sub & ~ndimage.binary_erosion(lake1_sub, iterations=1)
ocean_boundary = ocean_sub & ~ndimage.binary_erosion(ocean_sub, iterations=1)
lys, lxs = np.nonzero(lake1_boundary)
oys, oxs = np.nonzero(ocean_boundary)
print(f"lake1 boundary px in window: {len(lys)}; ocean boundary px: {len(oys)}")

# find the minimal-distance pair (brute force is fine: a few thousand x a few thousand is slow -- subsample both
# to every 2nd point and use a KD-tree-free vectorized min search in chunks)
from scipy.spatial import cKDTree
tree = cKDTree(np.stack([oys, oxs], axis=1))
dists, idxs = tree.query(np.stack([lys, lxs], axis=1))
best_i = np.argmin(dists)
best_ly, best_lx = lys[best_i], lxs[best_i]
best_oy, best_ox = oys[idxs[best_i]], oxs[idxs[best_i]]
best_d_px = dists[best_i]
# convert back to global native coords
g_ly, g_lx = best_ly + y0z, best_lx + x0z
g_oy, g_ox = best_oy + y0z, best_ox + x0z
print(f"minimal crossing: lake pt ({g_ly},{g_lx}) -> ocean pt ({g_oy},{g_ox}), dist={best_d_px:.2f}px = {best_d_px*step_km:.2f}km")

# build a short course: sample points along the straight line, pick the lowest nearby terrain at each step (within
# a small perpendicular jitter), same method as r137_extend_34's trace, but bounded to this short span
n_steps = max(int(best_d_px) + 1, 6)
ys_line = np.linspace(g_ly, g_oy, n_steps)
xs_line = np.linspace(g_lx, g_ox, n_steps)


def zval(y, x):
    ly, lx = int(round(y)) - Zy0, int(round(x)) - Zx0
    ly = max(0, min(zD.shape[0] - 1, ly)); lx = max(0, min(zD.shape[1] - 1, lx))
    return float(zD[ly, lx])


dy, dx = (g_oy - g_ly), (g_ox - g_lx)
norm = np.hypot(dy, dx)
perp = np.array([-dx, dy]) / max(norm, 1e-9)
course = []
for y, x in zip(ys_line, xs_line):
    cands = [(y, x), (y + perp[0] * 1.0, x + perp[1] * 1.0), (y - perp[0] * 1.0, x - perp[1] * 1.0)]
    best = min(cands, key=lambda p: zval(*p))
    course.append(dict(y=float(best[0]), x=float(best[1]), z=round(zval(*best), 1)))

course_len_km = float(np.sum(np.hypot(np.diff([c["y"] for c in course]), np.diff([c["x"] for c in course])))) * step_km
print(f"course: {len(course)} points, length {course_len_km:.2f}km, z range "
      f"{min(c['z'] for c in course):.1f}-{max(c['z'] for c in course):.1f}m")

# lake level (unchanged computation, re-derive quickly)
lys_full, lxs_full = np.nonzero(lake1)
lys_l, lxs_l = lys_full - Zy0, lxs_full - Zx0
valid = (lys_l >= 0) & (lys_l < zD.shape[0]) & (lxs_l >= 0) & (lxs_l < zD.shape[1])
lake_level_m = float(np.median(zD[lys_l[valid], lxs_l[valid]]))

channel_create = dict(
    status="PROPOSED, record-only -- NOT applied to any terrain/mask",
    reason="R137: the author's described NE lake-to-sea outlet channel does not exist in the partition's water "
           "classes -- it must be created as authored geography. REVISED from the first version: that course (98km, "
           "flat at lake level) was tracing the lake's own edge, not a channel. This is the correct short crossing "
           "at the pinch -- the minimal lake-shore-to-sea-shore gap found by nearest-boundary-point search.",
    course_native=course,
    course_length_km=round(course_len_km, 2),
    width_km=4.0,
    width_note="[PROPOSED] a few km per the author's instruction, unchanged from the first version.",
    semantics="The waterfall drop itself (full lake-to-sea fall over a short crossing), NOT the R12 staircase -- "
              "the staircase semantics belong between the lakes INSIDE the Carrand system, per the author's "
              "correction. A single short, steep profile carrying the entire level difference.",
    receiving_levels=dict(upstream_lake_id=1, upstream_level_m=round(lake_level_m, 1),
                           downstream_sea_level_m=0.0, drop_m=round(lake_level_m, 1)),
    crossing_endpoints=dict(lake_shore_native=[float(g_ly), float(g_lx)], sea_shore_native=[float(g_oy), float(g_ox)]),
    superseded_note="The first channel_create attempt (98.1km course along the lake edge) is WRONG and must not be "
                     "shown to the author; this object replaces it entirely.",
)

control_path = CONTROLS / "control_LPF-b1_full.json"
control = robust_load(control_path)
control["r137_channel_create"] = channel_create
control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
(RET / "code" / "r137_channel_create_result.json").write_text(json.dumps(channel_create, indent=1), encoding="utf-8")
print("\nwrote corrected channel_create to control")
