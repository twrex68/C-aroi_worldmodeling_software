"""CRITICAL BUG FOUND: my 'shore' definition (cls in [0,2,3] = sea/lake/channel) omitted cls==1 (FJORD) -- on a
fjord-marking project, this is almost certainly why many of the 103/262/32 flagged trunks showed as '>25km from
shore': they terminate at a FJORD, which I simply didn't count. Re-running the either-end diagnostic with the
corrected shore set [0,1,2,3] before concluding anything about broken extraction."""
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


def run(name, control_path, partition_path):
    control = robust_load(control_path)
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    trunks = [f for f in control["features"] if f["kind"] == "trunk_valley"]
    part = np.load(partition_path)
    cls = part["cls"]
    H, W = cls.shape
    shore_old = np.isin(cls, [0, 2, 3])
    shore_new = np.isin(cls, [0, 1, 2, 3])
    dist_old = ndimage.distance_transform_edt(~shore_old).astype(np.float32)
    dist_new = ndimage.distance_transform_edt(~shore_new).astype(np.float32)

    def d(field, pt):
        py, px = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return float(field[py, px]) * step_km

    beyond_old, beyond_new = [], []
    for t in trunks:
        poly = t["centreline_native"]
        p0, p1 = poly[0], poly[-1]
        dmin_old = min(d(dist_old, p0), d(dist_old, p1))
        dmin_new = min(d(dist_new, p0), d(dist_new, p1))
        if dmin_old > 25.0:
            beyond_old.append(t["id"])
        if dmin_new > 25.0:
            beyond_new.append((t["id"], round(dmin_new, 1)))

    print(f"[{name}] shore=[sea,lake,channel] (no fjord): {len(beyond_old)} trunks >25km")
    print(f"[{name}] shore=[sea,FJORD,lake,channel] (corrected): {len(beyond_new)} trunks >25km")
    resolved = set(beyond_old) - {b[0] for b in beyond_new}
    print(f"[{name}] resolved by including fjord: {len(resolved)} of {len(beyond_old)}")
    print(f"[{name}] still flagged even with fjord included: {len(beyond_new)}")
    if beyond_new:
        print("  remaining:", beyond_new[:30])
    return dict(old_count=len(beyond_old), new_count=len(beyond_new), resolved_by_fjord=len(resolved),
                still_flagged=beyond_new)


out = {}
out["LP"] = run("LP", CONTROLS / "control_LPF-b1_full.json", RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
out["KT"] = run("KT", CONTROLS / "control_KTF-b1_full.json", RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
(RET / "code" / "r137_fjordfix_result.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
