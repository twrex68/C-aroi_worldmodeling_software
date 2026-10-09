"""R135 LP lakes: apply the small number of tiny-overshoot trims found by lp_lake_check.py (<=5 km penetration)
directly to the built LP control's matching features (matched by source component id / plate, since the control's
own feature ids are re-numbered from the merged stroke list in build order); flag everything else (FLAG_ONLY) on
the control (no trim, no drainage pick) for the confirmation plate and the report. No auto-correction beyond the
tiny-overshoot trim R135 explicitly allows."""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import control_lib as CL

CONTROLS = RET / "controls"
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")


def water_at(cls, y, x):
    H, W = cls.shape
    iy, ix = int(round(y)), int(round(x))
    if 0 <= iy < H and 0 <= ix < W:
        return cls[iy, ix] == 2
    return False


def trim_feature(poly, first_w, last_w, at_start, at_end):
    if at_start and not at_end:
        return poly[last_w + 1:]
    if at_end and not at_start:
        return poly[:first_w]
    head, tail = poly[:first_w], poly[last_w + 1:]
    return head if len(head) >= len(tail) else tail


def main():
    control_path = CONTROLS / "control_LPF-b1_full.json"
    backup_path = CONTROLS / "control_LPF-b1_full_PRELAKECHECK.json"
    if not backup_path.exists():
        backup_path.write_text(control_path.read_text(encoding="utf-8"), encoding="utf-8")
    control = json.loads(backup_path.read_text(encoding="utf-8"))

    cls = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz", mmap_mode="r")["cls"]

    flags = []
    n_trimmed = 0
    for f in control["features"]:
        poly = np.array([[p["y"], p["x"]] for p in f["centreline_native"]])
        w = np.array([water_at(cls, p[0], p[1]) for p in poly])
        if not w.any():
            continue
        idxs = np.nonzero(w)[0]
        first_w, last_w = int(idxs.min()), int(idxs.max())
        at_start, at_end = first_w == 0, last_w == len(poly) - 1
        pen_pts = poly[first_w:last_w + 1]
        step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
        penetration_km = float(np.sum(np.hypot(np.diff(pen_pts[:, 0]), np.diff(pen_pts[:, 1])))) * step_km if len(pen_pts) > 1 else 0.0
        fully_in = at_start and at_end and w.all()
        if fully_in:
            category, action = "fully_within_lake", "FLAG_ONLY"
        elif at_start or at_end:
            category = "terminates_at_lake"
            action = "tiny_overshoot_trim" if penetration_km <= 5.0 else "FLAG_ONLY"
        else:
            category, action = "crosses_mid", "FLAG_ONLY"

        if action == "tiny_overshoot_trim":
            new_poly = trim_feature(poly, first_w, last_w, at_start, at_end)
            if len(new_poly) >= 2:
                f["centreline_native"] = CL.poly_to_native_dicts(new_poly)
                f["lp_lake_trim"] = dict(penetration_km=round(penetration_km, 2), category=category)
                n_trimmed += 1
            else:
                action = "FLAG_ONLY (trim left <2 pts, kept untouched)"
        if action.startswith("FLAG_ONLY"):
            f["lp_lake_flag"] = dict(category=category, penetration_km=round(penetration_km, 2), action=action)
        flags.append(dict(id=f["id"], kind=f["kind"], category=category, penetration_km=round(penetration_km, 2), action=action))

    control["lp_lake_flags"] = flags
    control["lp_lake_n_trimmed"] = n_trimmed
    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
    print(f"LP lake check on built control: {len(flags)} touching features, {n_trimmed} tiny-overshoot trimmed")
    for fl in flags:
        print(" ", fl)


if __name__ == "__main__":
    main()
