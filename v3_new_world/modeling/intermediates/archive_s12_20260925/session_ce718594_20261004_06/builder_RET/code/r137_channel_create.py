"""R137 item 2/3: build the channel_create [PROPOSED, record-only] object for the NE lake1-to-sea outlet, plus
fresh/salt channel_side tagging. No terrain is touched -- this is control-file metadata only, for the author's
confirm/veto via the narrows zoom plate.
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

zD = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy").astype(np.float64)
Zy0, Zx0 = 23, 12
step_km = 2.0446

# lake-1 surface level: sample elevation at every lake1 pixel (via the LEM), take the median (a lake is ~flat)
lys, lxs = np.nonzero(lake1)
lys_l, lxs_l = lys - Zy0, lxs - Zx0
valid = (lys_l >= 0) & (lys_l < zD.shape[0]) & (lxs_l >= 0) & (lxs_l < zD.shape[1])
lake_elevs = zD[lys_l[valid], lxs_l[valid]]
lake_level_m = float(np.median(lake_elevs))
print(f"Lake 1 surface level (median of {valid.sum()} sampled px): {lake_level_m:.1f} m "
      f"(p10={np.percentile(lake_elevs,10):.1f}, p90={np.percentile(lake_elevs,90):.1f})")

# narrows strip: y1542-1590, x4549-4562 (global/native coords) -- find a lowest-terrain N-S path across it
y0, y1, x0, x1 = 1542, 1590, 4549, 4562
course = []
for y in range(y0, y1 + 1):
    ly = y - Zy0
    if not (0 <= ly < zD.shape[0]):
        continue
    xs_local = np.arange(max(0, x0 - Zx0), min(zD.shape[1], x1 - Zx0 + 1))
    if len(xs_local) == 0:
        continue
    row = zD[ly, xs_local]
    xi = xs_local[np.argmin(row)]
    course.append(dict(y=float(y), x=float(xi + Zx0), z=float(row.min())))

print(f"course: {len(course)} points, z range {min(c['z'] for c in course):.1f} to {max(c['z'] for c in course):.1f} m")
course_len_km = float(np.sum(np.hypot(np.diff([c['y'] for c in course]), np.diff([c['x'] for c in course])))) * step_km
print(f"course length: {course_len_km:.1f} km (straight N-S span was 98km; this follows the lowest terrain so may differ)")

WIDTH_KM = 4.0  # [PROPOSED] a few km, picked from the narrows' own ~6km E-W pinch width (3 native cells) with margin

channel_create = dict(
    status="PROPOSED, record-only -- NOT applied to any terrain/mask",
    reason="R137: the author's described NE lake-to-sea outlet channel does not exist in the partition's water "
           "classes (the lake is separated from open sea by a ~6km strip of plain, cls=12) -- it must be created "
           "as authored geography, not discovered in the data.",
    course_native=course,
    course_length_km=round(course_len_km, 2),
    width_km=WIDTH_KM,
    width_note="[PROPOSED] a few km per the author's instruction; sized from the narrows' own ~6km E-W pinch "
                "(3 native cells at this sheet's ~2.04km/cell step), leaving a safety margin either side.",
    semantics="R12 stepped staircase: the channel steps down from the lake's surface level to sea level, with a "
              "waterfall at the lake-to-sea drop (the author's own naming for this feature).",
    receiving_levels=dict(upstream_lake_id=1, upstream_level_m=round(lake_level_m, 1),
                           downstream_sea_level_m=0.0,
                           drop_m=round(lake_level_m, 1)),
    narrows_zone_bbox=dict(y0=y0, y1=y1, x0=x0, x1=x1),
)

control_path = CONTROLS / "control_LPF-b1_full.json"
control = robust_load(control_path)
control["r137_channel_create"] = channel_create

# fresh/salt tagging
accounting = json.loads((RET / "code" / "r136_lake_accounting_result.json").read_text(encoding="utf-8"))
fresh_ids = sorted(set(it["id"] for it in accounting["lake_term_counts"]["1"]["items"]))
by_id = {f["id"]: f for f in control["features"]}
for fid in fresh_ids:
    f = by_id.get(fid)
    if f is not None:
        f["channel_side"] = "fresh"

narrows_cy, narrows_cx = float(np.mean([c["y"] for c in course])), float(np.mean([c["x"] for c in course]))
SALT_RADIUS_KM = 100.0
salt_ids = []
trunks = [f for f in control["features"] if f["kind"] == "trunk_valley"]
for t in trunks:
    if t["id"] in fresh_ids:
        continue
    poly = t["centreline_native"]
    p0, p1 = poly[0], poly[-1]
    d0 = np.hypot(p0["y"] - narrows_cy, p0["x"] - narrows_cx) * step_km
    d1 = np.hypot(p1["y"] - narrows_cy, p1["x"] - narrows_cx) * step_km
    dmin = min(d0, d1)
    if dmin <= SALT_RADIUS_KM:
        # only coastal (sea-touching) trunks count as salt-side, and must be NE-ish of the narrows (smaller y
        # or larger x than the narrows, i.e. roughly toward open sea, not back toward the lake)
        near_pt = p0 if d0 <= d1 else p1
        is_seaward_of_narrows = (near_pt["x"] >= narrows_cx - 10) or (near_pt["y"] <= narrows_cy + 10)
        if is_seaward_of_narrows:
            t["channel_side"] = "salt"
            salt_ids.append((t["id"], round(dmin, 1)))

print(f"\nfresh-side (northern-lake lake_draining group): {len(fresh_ids)} features tagged channel_side=fresh")
print(f"salt-side (coastal trunks within {SALT_RADIUS_KM}km NE of the narrows): {len(salt_ids)} tagged channel_side=salt")
for s in salt_ids:
    print(" ", s)

control["r137_channel_side_summary"] = dict(fresh_count=len(fresh_ids), salt_count=len(salt_ids),
                                             salt_ids=salt_ids, salt_radius_km=SALT_RADIUS_KM,
                                             narrows_centroid=[narrows_cy, narrows_cx])
control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
(RET / "code" / "r137_channel_create_result.json").write_text(json.dumps(channel_create, indent=1), encoding="utf-8")
print("\nwrote channel_create + channel_side tags to control")
