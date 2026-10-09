"""R137: find authored trunks whose ONE end is near Lake 1 and whose OTHER end is near open ocean -- these would be
the author's own drawn 'channel' strokes spanning lake-to-sea directly, independent of the partition's narrows
geometry (which found very few nearby strokes)."""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]
lake1 = lake_id_arr == 1
ocean = cls == 0
lake1_dist = ndimage.distance_transform_edt(~lake1)
ocean_dist = ndimage.distance_transform_edt(~ocean)
step_km = 2.0446
H, W = cls.shape


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
trunks = [f for f in control["features"] if f["kind"] == "trunk_valley"]


def d_lake(pt):
    py, px = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
    return float(lake1_dist[py, px]) * step_km


def d_ocean(pt):
    py, px = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
    return float(ocean_dist[py, px]) * step_km


spanning = []
for t in trunks:
    poly = t["centreline_native"]
    p0, p1 = poly[0], poly[-1]
    dl0, dl1 = d_lake(p0), d_lake(p1)
    do0, do1 = d_ocean(p0), d_ocean(p1)
    # one end near lake (<=10km), the OTHER end near ocean (<=10km)
    case_a = dl0 <= 10 and do1 <= 10
    case_b = dl1 <= 10 and do0 <= 10
    if case_a or case_b:
        spanning.append(dict(id=t["id"], dl0=round(dl0, 1), do0=round(do0, 1), dl1=round(dl1, 1), do1=round(do1, 1),
                              p0=(p0["y"], p0["x"]), p1=(p1["y"], p1["x"])))

print(f"trunks spanning lake1 (<=10km) to ocean (<=10km) directly: {len(spanning)}")
for s in spanning:
    print(" ", s)

# also relax to 25km each end, in case 10km is too strict
spanning25 = []
for t in trunks:
    poly = t["centreline_native"]
    p0, p1 = poly[0], poly[-1]
    dl0, dl1 = d_lake(p0), d_lake(p1)
    do0, do1 = d_ocean(p0), d_ocean(p1)
    case_a = dl0 <= 25 and do1 <= 25
    case_b = dl1 <= 25 and do0 <= 25
    if case_a or case_b:
        spanning25.append(dict(id=t["id"], dl0=round(dl0, 1), do0=round(do0, 1), dl1=round(dl1, 1), do1=round(do1, 1)))
print(f"\n(relaxed to 25km each end): {len(spanning25)}")
for s in spanning25:
    print(" ", s)

(RET / "code" / "r137_spanning_result.json").write_text(json.dumps(dict(strict10=spanning, relaxed25=spanning25), indent=1), encoding="utf-8")
