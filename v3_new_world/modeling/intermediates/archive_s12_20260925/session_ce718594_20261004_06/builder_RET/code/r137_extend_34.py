"""R137-2 remedy: extend each of the 34 remaining flagged trunks from its coast-nearer end to the nearest shore
(sea/fjord/lake/channel), via a terrain-guided path (greedy descent along the shore-distance gradient, nudged
toward locally lower ground -- an [PROPOSED] least-cost approximation in the spirit of R131's organic corridor,
not a true Dijkstra solve, given the short distances involved: 27-171 km over a handful of native cells).
Extension points are appended to the SAME feature (not a new feature), tagged with a mouth_extension provenance
note, as instructed.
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


control = robust_load(CONTROLS / "control_LPF-b1_full.json")
by_id = {f["id"]: f for f in control["features"]}
step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
H, W = cls.shape
shore = np.isin(cls, [0, 1, 2, 3])
shore_dist = ndimage.distance_transform_edt(~shore).astype(np.float64)
gy, gx = np.gradient(-shore_dist)  # points toward decreasing distance (toward shore)

# elevation, for a mild downhill preference (LP cropped baseline, GLOBAL window offset 23,12)
zD_full = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy").astype(np.float64)
Zy0, Zx0 = 23, 12


def zval(y, x):
    ly, lx = int(round(y)) - Zy0, int(round(x)) - Zx0
    ly = max(0, min(zD_full.shape[0] - 1, ly))
    lx = max(0, min(zD_full.shape[1] - 1, lx))
    return float(zD_full[ly, lx])


def trace_to_shore(y0, x0, max_steps=400, step_px=1.0):
    path = [(y0, x0)]
    y, x = y0, x0
    for _ in range(max_steps):
        iy, ix = int(round(y)), int(round(x))
        if 0 <= iy < H and 0 <= ix < W and shore[iy, ix]:
            break
        dy, dx = gy[max(0, min(H - 1, iy)), max(0, min(W - 1, ix))], gx[max(0, min(H - 1, iy)), max(0, min(W - 1, ix))]
        norm = np.hypot(dy, dx)
        if norm < 1e-9:
            break
        dy, dx = dy / norm, dx / norm
        # mild downhill nudge: sample two lateral candidates perpendicular to (dy,dx), prefer lower elevation
        perp = np.array([-dx, dy])
        cand_centre = (y + dy * step_px, x + dx * step_px)
        cand_left = (cand_centre[0] + perp[0] * 0.3, cand_centre[1] + perp[1] * 0.3)
        cand_right = (cand_centre[0] - perp[0] * 0.3, cand_centre[1] - perp[1] * 0.3)
        zc, zl, zr = zval(*cand_centre), zval(*cand_left), zval(*cand_right)
        best = min((zc, cand_centre), (zl, cand_left), (zr, cand_right), key=lambda t: t[0])
        y, x = best[1]
        path.append((y, x))
    return path


def robust_load2(path):
    return robust_load(path)


diag = json.loads((RET / "code" / "r137_fjordfix_result.json").read_text(encoding="utf-8"))
remaining = diag["LP"]["still_flagged"]  # (id, dmin)
print("extending", len(remaining), "trunks")

n_extended = 0
total_added_km = []
for fid, dmin in remaining:
    f = by_id[fid]
    poly = f["centreline_native"]
    p0, p1 = poly[0], poly[-1]
    # determine which end is actually nearer the shore (coast-nearer end)
    def d(pt):
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return shore_dist[iy, ix] * step_km
    d0, d1 = d(p0), d(p1)
    near_is_p0 = d0 <= d1
    ny, nx = (p0["y"], p0["x"]) if near_is_p0 else (p1["y"], p1["x"])
    path = trace_to_shore(ny, nx)
    new_pts = [dict(y=float(py), x=float(px)) for py, px in path[1:]]  # exclude the starting (already-existing) point
    if not new_pts:
        print(f"  {fid}: already effectively at shore (no extension needed)")
        continue
    added_km = float(np.sum(np.hypot(np.diff([p[0] for p in path]), np.diff([p[1] for p in path])))) * step_km
    if near_is_p0:
        f["centreline_native"] = list(reversed(new_pts)) + poly  # prepend before p0, order: new...->p0->...->p1
    else:
        f["centreline_native"] = poly + new_pts  # append after p1
    f["mouth_extension"] = dict(
        note="[PROPOSED, R137-2 remedy] extended from the coast-nearer end to the nearest shore (sea/fjord/lake/"
             "channel) via a shore-distance-gradient + mild downhill-nudge path -- an approximate least-cost "
             "corridor, not a full Dijkstra solve, given the short span involved. The original authored centreline "
             "is unchanged; these points are appended/prepended, not inserted into it.",
        extended_end="p0" if near_is_p0 else "p1", added_km=round(added_km, 2),
        original_gap_km=round(min(d0, d1), 2), n_new_points=len(new_pts))
    n_extended += 1
    total_added_km.append(added_km)
    print(f"  {fid}: extended {f['mouth_extension']['extended_end']} by {added_km:.1f}km ({len(new_pts)} pts), was {min(d0,d1):.1f}km short")

control_path = CONTROLS / "control_LPF-b1_full.json"
backup_path = CONTROLS / "control_LPF-b1_full_PRER137EXTEND.json"
if not backup_path.exists():
    backup_path.write_text(json.dumps(robust_load2(control_path), indent=1), encoding="utf-8")
control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
print(f"\nextended {n_extended}/{len(remaining)}; mean added length {np.mean(total_added_km):.1f}km, "
      f"total {np.sum(total_added_km):.1f}km")
