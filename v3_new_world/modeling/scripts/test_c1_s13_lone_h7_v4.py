"""H7 v3/v4 parity plus a clear-screen edge-touch counterexample.

REUSE CHECK: compares same-line saved reports and calls the installed v50
lone_checks in the synthetic fixture. No terrain or depression math is copied.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy import ndimage

import c1_s13_lone_h7_v4 as gate
import l3_mountain_lem_v50 as lem

ap = argparse.ArgumentParser()
ap.add_argument("--old", type=Path, required=True)
ap.add_argument("--new", type=Path, required=True)
ap.add_argument("--clipped-lone", type=int)
a = ap.parse_args()
old = json.loads(a.old.read_text(encoding="utf-8"))
new = json.loads(a.new.read_text(encoding="utf-8"))
assert old["schema"] == "cearoi_h7_saved_shape_v3"
assert new["schema"] == "cearoi_h7_saved_shape_v4"
for key in ("slug", "window", "inputs", "counts", "evidence_sha256", "helper_sha256",
            "h7_acceptance_status", "height_and_prominence_status"):
    assert old[key] == new[key], key
assert len(old["lones"]) == len(new["lones"])
assert old["morphology_coverage"]["measured"] == new["morphology_coverage"]["measured"]
clipped = 0
for before, after in zip(old["lones"], new["lones"]):
    assert before["lone"] == after["lone"]
    for key, value in before.items():
        if key == "morphology_status" and before["lone"] == a.clipped_lone:
            assert value == "measured_not_classified"
            assert after[key] == "measured_window_partial"
        else:
            assert after[key] == value, (before["lone"], key)
    assert set(after) == set(before) | {"footprint_support"}
    support = after["footprint_support"]
    if before["lone"] == a.clipped_lone:
        assert support["status"] == "window_clipped"
        assert "left" in support["touches_window_edges"]
        clipped += 1
    else:
        assert support["status"] == "contained_in_saved_window"
assert clipped == int(a.clipped_lone is not None)
assert new["morphology_coverage"]["footprints_window_clipped"] == clipped
assert new["parent_shape_status"] == old["shape_status"]
assert new["shape_status"] == old["shape_status"] == "hold"

# A locally clear edge-touching lone must not become a full-lone clear result.
with TemporaryDirectory() as td:
    root = Path(td)
    part, stage = root / "partition_toy", root / "stage_toy"
    part.mkdir(); stage.mkdir()
    yy, xx = np.indices((61, 61))
    rr = np.hypot(yy - 30, xx - 5)
    cls = np.full((61, 61), 12, np.uint8)
    cls[rr <= 8] = 5
    z = (1000 + 250 * np.exp(-(rr / 7) ** 2)).astype(np.float32)
    dom = np.ones_like(cls, bool)
    cp, hp, dp, rp = part / "toy_partition.npy", root / "final.npy", stage / "toy_lem_domain.npy", stage / "report.json"
    np.save(cp, cls); np.save(hp, z); np.save(dp, dom)
    lab, n = ndimage.label(cls == 5, lem.S8_)
    assert n == 1
    row = lem.lone_checks(z, z, cls, lab, 1, ndimage.find_objects(lab)[0], 2, 2.0, 1.0, dom=dom)
    assert row["shape_ok_dom"] and not row["spike"]
    rp.write_text(json.dumps({"slug": "toy", "window": [0, 0, 61, 61],
                              "partition": part.name, "field": "unused", "step_km": 1.5,
                              "lone_prominence_v19": {"all_rows": [row]}}), encoding="utf-8")
    report = gate.assess("toy", rp, cp, "cls", dp, hp, selected=[1], cell_km=[2.0, 1.0])
    assert report["parent_shape_status"] == "screen_clear"
    assert report["shape_status"] == "hold"
    assert report["lones"][0]["footprint_support"]["status"] == "window_clipped"
print(f"H7 v3/v4 parity and clear-screen edge hold passed: {len(new['lones'])} identities, {clipped} clipped")
