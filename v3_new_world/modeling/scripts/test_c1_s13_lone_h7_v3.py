"""Compare H7 v2/v3 saved reports: clipping is the only semantic delta.

REUSE CHECK: reads the same-line v2/v3 reports; no terrain or morphology
algorithm is copied. Numeric timing and new edge-support metadata may differ.
"""
import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--old", type=Path, required=True)
ap.add_argument("--new", type=Path, required=True)
ap.add_argument("--clipped-lone", type=int)
a = ap.parse_args()
old = json.loads(a.old.read_text(encoding="utf-8"))
new = json.loads(a.new.read_text(encoding="utf-8"))
assert old["schema"] == "cearoi_h7_saved_shape_v2"
assert new["schema"] == "cearoi_h7_saved_shape_v3"
for key in ("slug", "window", "inputs", "evidence_sha256", "helper_sha256", "counts",
            "shape_status", "h7_acceptance_status", "height_and_prominence_status", "scope"):
    assert old[key] == new[key], key
assert old["morphology_coverage"]["measured"] == new["morphology_coverage"]["measured"]
assert old["morphology_coverage"]["total"] == new["morphology_coverage"]["total"]
assert old["morphology_coverage"]["selected_lones"] == new["morphology_coverage"]["selected_lones"]
assert len(old["lones"]) == len(new["lones"])
seen = 0
for before, after in zip(old["lones"], new["lones"]):
    assert before["lone"] == after["lone"]
    for key in before:
        if key == "exterior_profile":
            continue
        assert before[key] == after[key], (before["lone"], key)
    assert set(before) == set(after)
    if "exterior_profile" not in before:
        continue
    bp, ap_ = before["exterior_profile"], after["exterior_profile"]
    if before["lone"] == a.clipped_lone:
        assert bp["status"] == "measured"
        assert ap_["status"] == "window_clipped"
        assert ap_["support"]["minimum_edge_clearance_km"] < 20.0
        assert "octants" not in ap_ and "any_octant_recovers_30m" not in ap_
        seen += 1
    else:
        support = ap_["support"]
        assert support["minimum_edge_clearance_km"] >= 20.0
        unchanged = {k: v for k, v in ap_.items() if k != "support"}
        assert bp == unchanged, before["lone"]
assert seen == int(a.clipped_lone is not None)
assert new["morphology_coverage"]["exterior_window_clipped"] == seen
print(f"H7 v2/v3 parity passed: {len(new['lones'])} identities, {seen} clipped")
