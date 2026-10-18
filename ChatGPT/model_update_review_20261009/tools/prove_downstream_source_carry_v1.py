"""Recheck the retained 128x128 source-carry downstream runs and render their diff."""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
E = ROOT / "ChatGPT/model_update_review_20261009/evidence"
OUT = E / "source_carry_downstream_diff_v1"
WINDOW = np.s_[3181:3309, 3374:3502]


def file_record(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1 << 20), b""):
            h.update(part)
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size,
            "sha256": h.hexdigest()}


def main():
    field_path = E / "source_carry_window_field_v2/lp_uplift_field.npz"
    with np.load(field_path, allow_pickle=False) as field:
        water = field["source_selected_water"][WINDOW]
        datum = field["source_reference_m"][WINDOW]
        minimum = field["source_minimum_land_height_m"][WINDOW]
    finite = np.isfinite(minimum)
    names = {
        "driver": E / "driver_source_v44_floor/lp_lem.npy",
        "seam": E / "seam_source_v7_floor/lp_lem.npy",
        "glacial": E / "glacial_source_v10_floor/lp_glacial.npy",
        "plains_v9": E / "plains_source_v9_floor/lp_elev_v17.npy",
        "plains_v10": E / "plains_source_v10_floor/lp_elev_v17.npy",
        "integrity_v5": E / "integrity_source_v5_floor/lp_elev_integrity.npy",
        "integrity_v6": E / "integrity_source_v6_floor/lp_elev_integrity.npy",
    }
    z = {key: np.load(path, allow_pickle=False) for key, path in names.items()}
    if any(arr.shape != (128, 128) for arr in z.values()):
        raise ValueError("Wrong native-window shape")
    null_pairs = {
        "plains": (E / "plains_null_v9_replay", E / "plains_null_v10_replay",
                   ["lp_elev_v17.npy", "lp_lake_bed.npy", "lp_v17_sheet_plate.png"]),
        "integrity": (E / "integrity_source_v5_floor", E / "integrity_null_v6_replay",
                      ["lp_elev_integrity.npy", "lp_integrity_basins.npy", "lp_integrity_cut.npy",
                       "lp_integrity_fill.npy", "lp_integrity_sinks.npy", "lp_integrity_plate.png"]),
    }
    parity = {stage: {name: file_record(left / name)["sha256"] == file_record(right / name)["sha256"]
                      for name in paths} for stage, (left, right, paths) in null_pairs.items()}
    if not all(all(results.values()) for results in parity.values()):
        raise ValueError("Null output hash mismatch")

    water_errors = {key: int(np.count_nonzero(arr[water] != datum[water])) for key, arr in z.items()}
    floor_failures = {key: int(np.count_nonzero(arr[finite] < minimum[finite])) for key, arr in z.items()}
    if any(water_errors.values()) or any(floor_failures[key] for key in ("driver", "seam", "glacial", "plains_v10", "integrity_v6")):
        raise ValueError("Selected water or carried dry-shore floor was lost")
    plain_report = json.loads((E / "plains_source_v10_floor/lp_heights_v17.json").read_text(encoding="utf-8"))
    integrity_report = json.loads((E / "integrity_source_v6_floor/integrity.json").read_text(encoding="utf-8"))
    if not plain_report["all_green"] or integrity_report["after"]["unresolved_km2"]:
        raise ValueError("Downstream stage gates failed")
    metrics = {
        "schema": "source-carry-downstream-window-v1", "status": "BOUNDED_ENGINEERING_PROOF",
        "origin_yx": [3181, 3374], "shape": [128, 128], "driver_steps": 5,
        "water_cells": int(water.sum()), "finite_dry_shore_floor_cells": int(finite.sum()),
        "water_mismatch_cells": water_errors, "dry_shore_below_minimum_cells": floor_failures,
        "v9_plains_worst_shortfall_m": float(np.max(np.maximum(minimum[finite] - z["plains_v9"][finite], 0))),
        "v5_integrity_worst_shortfall_m": float(np.max(np.maximum(minimum[finite] - z["integrity_v5"][finite], 0))),
        "source_aware_plains_changed_cells": int(np.count_nonzero(z["plains_v9"] != z["plains_v10"])),
        "source_aware_plains_floor_repair": plain_report["stage"]["source_minimum"],
        "integrity_floor_constraint_changed_cells": int(np.count_nonzero(z["integrity_v5"] != z["integrity_v6"])),
        "integrity_unresolved_km2": integrity_report["after"]["unresolved_km2"],
        "null_output_hashes_equal": parity,
        "artifacts": {"field": file_record(field_path), **{key: file_record(path) for key, path in names.items()}},
        "limits": ["Review-only field derived from an older LP field; no complete Stage C v26 producer run.",
                   "Five driver steps, not the full erosion duration.",
                   "This window has no glacial sources and seam grading changed no cells.",
                   "Water and floor carry do not establish discharge, bed hydraulics, or full-sheet acceptance."],
    }

    fig, axes = plt.subplots(2, 2, figsize=(11, 10))
    fig.subplots_adjust(left=.07, right=.96, top=.91, bottom=.11, wspace=.15, hspace=.28)
    panels = [("plains_v9", "Installed plains v9 · source field"),
              ("plains_v10", "Source-aware plains v10"),
              ("integrity_v5", "Installed integrity v5"),
              ("integrity_v6", "Source-aware integrity v6")]
    for ax, (key, title) in zip(axes.flat, panels):
        im = ax.imshow(z[key], cmap="terrain", vmin=500, vmax=900, interpolation="nearest")
        ax.contour(water, levels=[.5], colors="cyan", linewidths=.7)
        if key in ("plains_v9", "integrity_v5"):
            bad = finite & (z[key] < minimum)
            yy, xx = np.nonzero(bad)
            ax.scatter(xx, yy, s=8, facecolors="none", edgecolors="red", linewidths=.6)
        ax.set_title(title)
        ax.set_xlabel("Native east cell")
        ax.set_ylabel("Native south cell")
        fig.colorbar(im, ax=ax, shrink=.78, label="Elevation (m)")
    fig.suptitle("Carrand feature-shore · downstream source carry (128 × 128 LP cells)")
    fig.text(.5, .025, "Cyan: selected water. Red rings: dry-shore cells below approved minimum. "
             "v9: 74; v10: 0 · integrity v5: 11; v6: 0. Engineering proof, not final terrain.",
             ha="center", fontsize=9)
    fig.savefig(OUT.with_suffix(".png"), dpi=150, facecolor="white")
    plt.close(fig)
    OUT.with_suffix(".json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"water_mismatch_cells": water_errors, "floor_failures": floor_failures,
                      "null_parity": parity, "output": str(OUT)}, indent=2))


if __name__ == "__main__":
    main()
