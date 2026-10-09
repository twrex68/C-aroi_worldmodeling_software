"""Apply the author's Kethara island correction to a new, provenance-bound target file.

Does not change shared registration files or authorize a placement. Component IDs
are valid only for the hashed world mask and specified labeling convention.
"""
import argparse
import json
from pathlib import Path
from c1_registration_review_v1 import PROJECT, sha256

def prepare(output):
    original = PROJECT / "v3_new_world/modeling/intermediates/registration_components.json"
    mask = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
    evidence = PROJECT / "ChatGPT/physical_model/outputs/review_20260918_01/kethara_excluded_islands.json"
    targets = json.loads(original.read_text(encoding="utf-8"))
    islands = json.loads(evidence.read_text(encoding="utf-8"))["components"]
    if any(row["assigned_to"] for row in islands):
        raise ValueError("Conflicting continent ownership; inspect rather than silently reassign")
    old = targets["kethara"]["world_components"]
    additions = sorted({row["component"] for row in islands} - set(old))
    targets["kethara"]["world_components"] = sorted(set(old) | set(additions))
    data = {
        "_meta": "Author correction 2026-09-18 R2: Kethara islands exist on composite; include previously excluded corresponding islands. Placement remains a proposal.",
        "world_mask_sha256": sha256(mask),
        "labeling": "c1_registration_review_v1.components, 4-connected, no longitude wrap; clear rows from int(112/120*height) before labeling",
        "inputs": {str(p): sha256(p) for p in (original, mask, evidence)},
        "kethara_added_components": additions,
        "targets": targets,
        "limitations": "This repairs the demonstrated omissions. Fresh source extraction and a full-sheet island inventory must still test for other omissions; overlap alone is not a complete inventory."
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Added {len(additions)} Kethara components; saved {output}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True, type=Path)
    prepare(ap.parse_args().output)
