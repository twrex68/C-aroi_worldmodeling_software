"""Coordinator addendum item 3: check every extracted Kethara stroke against the lake/channel mask (partition cls
2+3) and flag any that cross or terminate inside a lake -- list them, suggest a reading, do NOT reroute or trim.
Checked against the MERGED KE strokes (native-space, post dedup) so each physical stroke is checked once."""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

merged = json.loads((RET / "merged" / "KE_merged.json").read_text(encoding="utf-8"))
cls = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_partition.npz", mmap_mode="r")["cls"]
H, W = cls.shape
water = np.isin(cls, (2, 3))


def sample_water(poly):
    pts = np.asarray(poly, dtype=np.float64)
    iy = np.clip(np.round(pts[:, 0]).astype(int), 0, H - 1)
    ix = np.clip(np.round(pts[:, 1]).astype(int), 0, W - 1)
    return water[iy, ix]


collisions = []
for colour in ("red", "orange"):
    for c in merged[colour]:
        polys = [("main", c["main_poly_native"])] + [(f"branch{j+1}", b["poly_native"]) for j, b in enumerate(c["branches"])]
        for part_name, poly in polys:
            if len(poly) < 2:
                continue
            w = sample_water(poly)
            if not w.any():
                continue
            frac_in = float(w.mean())
            starts_in = bool(w[0]); ends_in = bool(w[-1])
            # crossing = water encountered mid-line but NOT simply starting or ending there
            crosses_mid = bool(w[1:-1].any()) if len(w) > 2 else False
            if starts_in and ends_in:
                reading = "runs entirely within mapped lake water (or both ends land inside it) -- likely the fjord draining to/through the lake, or the author drew over the lake fill"
            elif starts_in or ends_in:
                reading = "terminates inside the lake -- plausible fjord-to-lake drainage (the trunk/branch mouth opening into the lake)"
            elif crosses_mid:
                reading = "crosses the lake mid-line while both ends are on land -- likely the stroke passing over/behind the lake polygon (drawn-blind overlap, not an intended drainage link)"
            else:
                reading = "touches water only at isolated points -- likely incidental (stroke grazes the lake boundary)"
            collisions.append(dict(colour=colour, component_id=c["component_id"],
                                    source_plate=c.get("source_plate", "KE"), part=part_name,
                                    n_points=len(poly), water_fraction=round(frac_in, 3),
                                    starts_in_water=starts_in, ends_in_water=ends_in,
                                    crosses_mid=crosses_mid, suggested_reading=reading))

print(f"Total lake-collision strokes: {len(collisions)}")
for col in collisions:
    print(col)
(RET / "extractions" / "KE_lake_collisions.json").write_text(json.dumps(collisions, indent=1), encoding="utf-8")
print("saved KE_lake_collisions.json")
