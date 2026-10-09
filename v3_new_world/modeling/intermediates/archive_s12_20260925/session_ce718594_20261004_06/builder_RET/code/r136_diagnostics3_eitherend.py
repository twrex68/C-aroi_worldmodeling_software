"""Coordinator follow-up: re-test each trunk's >25km shoreline flag using MIN(dist(end0), dist(end1)) instead of
poly[0] only, to check whether the seaward-first orientation convention mis-picked the mouth for some trunks. Also
reports, among trunks that stop being flagged under either-end logic, how many have their closer (true) shore end
at poly[-1] -- i.e. orientation was backwards for them.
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

    def d_km(pt):
        py, px = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return float(water_dist[py, px]) * step_km

    # original poly[0]-only result (for comparison)
    old_flagged = set()
    for t in trunks:
        if d_km(t["centreline_native"][0]) > 25.0:
            old_flagged.add(t["id"])

    on_shore, within25, beyond25 = 0, 0, []
    backwards_fixed = []  # trunks un-flagged where the TRUE close end is poly[-1], not poly[0]
    for t in trunks:
        poly = t["centreline_native"]
        d0, d1 = d_km(poly[0]), d_km(poly[-1])
        dmin = min(d0, d1)
        close_end = "poly[0]" if d0 <= d1 else "poly[-1]"
        if dmin <= 1.0:
            on_shore += 1
        elif dmin <= 25.0:
            within25 += 1
        else:
            beyond25.append((t["id"], round(dmin, 1), close_end))
        if t["id"] in old_flagged and dmin <= 25.0:
            # stopped being flagged under either-end logic
            backwards_fixed.append((t["id"], round(d0, 1), round(d1, 1), close_end))

    new_flagged_ids = {b[0] for b in beyond25}
    print(f"\n[{name}] EITHER-END trunk mouth check (n={len(trunks)} trunks):")
    print(f"  on shore (<=1km, either end): {on_shore}")
    print(f"  1-25 km away (either end): {within25}")
    print(f"  >25 km away on BOTH ends (flag candidates): {len(beyond25)}")
    print(f"  [comparison] old poly[0]-only flagged count: {len(old_flagged)}")
    print(f"  trunks that stopped being flagged (closer end was within 25km): {len(backwards_fixed)}")
    n_backwards = sum(1 for b in backwards_fixed if b[3] == "poly[-1]")
    print(f"    of those, {n_backwards} had their TRUE close end at poly[-1] (orientation was backwards for them)")
    if backwards_fixed:
        print("    sample (id, d0=dist@poly[0], d1=dist@poly[-1], true_close_end):", backwards_fixed[:15])
    return dict(on_shore=on_shore, within25=within25, beyond25=len(beyond25),
                old_poly0_only_flagged=len(old_flagged), stopped_being_flagged=len(backwards_fixed),
                stopped_backwards_orientation=n_backwards, beyond25_list=beyond25,
                backwards_fixed_list=backwards_fixed)


out = {}
out["LP"] = run("LP", CONTROLS / "control_LPF-b1_full.json", RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
out["KT"] = run("KT", CONTROLS / "control_KTF-b1_full.json", RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
(RET / "code" / "r136_diagnostics3_eitherend_result.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
