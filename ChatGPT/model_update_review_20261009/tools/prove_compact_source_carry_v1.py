"""Verify the bounded compact Stage C field against its retained dense-marker run."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
E = ROOT / "ChatGPT/model_update_review_20261009/evidence"
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
import l3_source_support_v1 as SOURCE


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def record(path):
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size,
            "sha256": sha(path)}


def main():
    dense_path = E / "source_carry_window_field_v2/lp_uplift_field.npz"
    compact_path = E / "source_carry_window_field_v3/lp_uplift_field.npz"
    reference_path = ROOT / "v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_elev_feathered.npy"
    with np.load(dense_path, allow_pickle=False) as dense, np.load(compact_path, allow_pickle=False) as compact:
        if "source_reference_m" in compact.files:
            raise ValueError("Compact field still contains a dense reference")
        expected = dense["source_reference_m"]
        original = np.load(reference_path, mmap_mode="r")
        reconstructed = SOURCE.reference_from_field(compact, np.s_[:, :], original)
        mismatch = int(np.count_nonzero(reconstructed != expected))
    if mismatch:
        raise ValueError(f"Reference mismatch at {mismatch} cells")

    stages = {
        "driver": ("driver_source_v44_floor", "driver_source_v44_compact",
                   ["lp_lem_domain.npy", "lp_lem_raw.npy", "lp_lem_start.npy", "lp_lem.npy", "lp_lem_sheet_plate.png"]),
        "plains": ("plains_source_v10_floor", "plains_source_v10_compact",
                   ["lp_elev_v17.npy", "lp_lake_bed.npy", "lp_v17_sheet_plate.png"]),
        "integrity": ("integrity_source_v6_floor", "integrity_source_v6_compact",
                      ["lp_elev_integrity.npy", "lp_integrity_basins.npy", "lp_integrity_cut.npy",
                       "lp_integrity_fill.npy", "lp_integrity_sinks.npy", "lp_integrity_plate.png"]),
    }
    parity = {name: {filename: sha(E / old / filename) == sha(E / new / filename)
                     for filename in names} for name, (old, new, names) in stages.items()}
    if not all(all(item.values()) for item in parity.values()):
        raise ValueError("Dense/compact downstream output mismatch")
    cap = 256 * 1024 * 1024
    if compact_path.stat().st_size > cap:
        raise ValueError("Compact field exceeds the approved per-job output cap")
    result = {"schema": "source-carry-compact-field-proof-v1", "status": "BOUNDED_ENGINEERING_PROOF",
              "grid_shape": [7572, 8192], "selected_window_origin_yx": [3181, 3374],
              "selected_window_shape": [128, 128], "cap_bytes": cap,
              "dense_field": record(dense_path), "compact_field": record(compact_path),
              "bytes_saved": dense_path.stat().st_size - compact_path.stat().st_size,
              "reference_mismatch_cells": mismatch, "downstream_hashes_equal": parity,
              "limits": ["The compact field is a review-only derivative, not a full Stage C producer result.",
                         "One selected source window and five driver steps; whole-sheet peak memory and runtime remain unmeasured.",
                         "A 256 MiB field result does not by itself prove every future support pack or full run stays under the cap."]}
    output = E / "source_carry_compact_field_proof_v1.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"bytes_saved": result["bytes_saved"], "compact_bytes": compact_path.stat().st_size,
                      "reference_mismatch_cells": mismatch, "all_stage_hashes_equal": True}, indent=2))


if __name__ == "__main__":
    main()
