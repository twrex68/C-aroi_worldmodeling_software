"""2a: fix orient_trunk_seaward_first's lingering effect directly on the stored data. For every trunk, determine
the TRUE shore-near end (sea/fjord/lake/channel, either-end logic) and ensure it sits at poly[0] -- reverse the
point list if the near end is currently poly[-1]. Report how many flipped, per district.
"""
import json
import sys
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
    part = np.load(partition_path)
    cls = part["cls"]
    H, W = cls.shape
    shore = np.isin(cls, [0, 1, 2, 3])
    shore_dist = ndimage.distance_transform_edt(~shore).astype(np.float64)

    def d(pt):
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return shore_dist[iy, ix] * step_km

    trunks = [f for f in control["features"] if f["kind"] == "trunk_valley"]
    n_flipped = 0
    flipped_ids = []
    for t in trunks:
        poly = t["centreline_native"]
        d0, d1 = d(poly[0]), d(poly[-1])
        if d1 < d0:  # poly[-1] is the true near (mouth) end -- reverse
            t["centreline_native"] = list(reversed(poly))
            t["r136_2a_reoriented"] = True
            n_flipped += 1
            flipped_ids.append(t["id"])
    print(f"[{name}] {n_flipped}/{len(trunks)} trunks reoriented (poly[0] now consistently the shore-near mouth end)")
    control["r136_2a_orientation_fix"] = dict(n_flipped=n_flipped, n_trunks=len(trunks), flipped_ids=flipped_ids[:300])
    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
    return n_flipped, flipped_ids


backup_lp = CONTROLS / "control_LPF-b1_full_PRE2A.json"
if not backup_lp.exists():
    backup_lp.write_text(json.dumps(robust_load(CONTROLS / "control_LPF-b1_full.json"), indent=1), encoding="utf-8")
backup_kt = CONTROLS / "control_KTF-b1_full_PRE2A.json"
if not backup_kt.exists():
    backup_kt.write_text(json.dumps(robust_load(CONTROLS / "control_KTF-b1_full.json"), indent=1), encoding="utf-8")

run("LP", CONTROLS / "control_LPF-b1_full.json", RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
run("KT", CONTROLS / "control_KTF-b1_full.json", RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
