"""Corrected shoreline-termination diagnostic: only a TRUNK's MOUTH end (poly[0], by the existing
orient_trunk_seaward_first convention) is supposed to reach a real shore; a trunk's poly[-1] is its upland head
(legitimately far from any shore) and a tributary's non-parent end is usually another interior headwater, not a
shore address, UNLESS it's one of the lake/channel-draining branches already separately identified. The first
diagnostics.py run checked BOTH ends of EVERY authored feature and so wildly overcounted '>25km' cases with
headwaters/junctions that were never meant to touch a shore -- this is the corrected, meaningful version, trunks
only.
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


def run(name, control_path, partition_path):
    control = robust_load(control_path)
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    trunks = [f for f in control["features"] if f["kind"] == "trunk_valley"]
    part = np.load(partition_path)
    cls = part["cls"]
    H, W = cls.shape
    water_dist = ndimage.distance_transform_edt(~np.isin(cls, [0, 2, 3])).astype(np.float32)
    on_shore, within25, beyond25 = 0, 0, []
    for t in trunks:
        pt = t["centreline_native"][0]  # mouth end, by orient_trunk_seaward_first
        py, px = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        d_km = float(water_dist[py, px]) * step_km
        if d_km <= 1.0:
            on_shore += 1
        elif d_km <= 25.0:
            within25 += 1
        else:
            beyond25.append((t["id"], round(d_km, 1)))
    print(f"[{name}] TRUNK MOUTH shoreline check (n={len(trunks)} trunks, poly[0] only):")
    print(f"  already on shore (<=1km): {on_shore}")
    print(f"  1-25 km away (would snap): {within25}")
    print(f"  >25 km away (flag candidates): {len(beyond25)}")
    if beyond25:
        print("  flagged:", beyond25[:15])
    return dict(on_shore=on_shore, within25=within25, beyond25=len(beyond25), beyond25_list=beyond25)


out = {}
out["LP"] = run("LP", CONTROLS / "control_LPF-b1_full.json", RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
out["KT"] = run("KT", CONTROLS / "control_KTF-b1_full.json", RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
(RET / "code" / "r136_diagnostics2_result.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
