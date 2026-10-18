"""Measured five-step native LP driver comparison; engineering plate only."""
import json
import hashlib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
AUDIT = ROOT / "ChatGPT/model_update_review_20261009/evidence"
PACK = ROOT / "ChatGPT/world_model/evidence/carrand_source_carry_v3.work/carrand_feature_shore_support.npz"
OLD = AUDIT / "driver_null_v43"
NEW = AUDIT / "driver_source_v44"
NULL = AUDIT / "driver_null_v44"


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def artifact(path):
    path = Path(path)
    return {"path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "bytes": path.stat().st_size, "sha256": sha(path)}


def main():
    a = np.load(OLD / "lp_lem.npy", allow_pickle=False)
    b = np.load(NEW / "lp_lem.npy", allow_pickle=False)
    with np.load(PACK, allow_pickle=False) as pack:
        wet = pack["selected_water"]
        land = pack["eligible_land"]
        level = pack["water_surface_m"]
        minimum = pack["minimum_land_height_m"]
    if a.shape != (128, 128) or b.shape != a.shape:
        raise ValueError("Native window shape mismatch")
    d = b - a
    below = land & (b < minimum - 0.001)
    names = ("lp_lem_domain.npy", "lp_lem_raw.npy", "lp_lem_start.npy", "lp_lem.npy", "lp_lem_sheet_plate.png")
    null_hashes = {name: {"v43": sha(OLD / name), "v44": sha(NULL / name)} for name in names}
    driver_report = json.loads((NEW / "report.json").read_text(encoding="utf-8"))
    metrics = {
        "schema": "source-carry-driver-window-diff-v1",
        "origin_yx": [3181, 3374], "shape": [128, 128],
        "cell_step_km_yx": [2.246173509136839, 1.6803444096009947],
        "center_latlon_deg": [41.91690487138514, 59.604318833210066],
        "driver_steps": 5, "workers": 1,
        "null_output_hashes_equal": all(pair["v43"] == pair["v44"] for pair in null_hashes.values()),
        "null_output_hashes": null_hashes,
        "positive_driver_gates": driver_report["gates"],
        "artifacts": {
            "retained_source_field": artifact(ROOT / "v3_new_world/modeling/intermediates/rf1/uplift_field_20260927_v2_lp/lp_uplift_field.npz"),
            "source_pack": artifact(PACK),
            "review_only_carried_field": artifact(AUDIT / "source_carry_window_field_v1/lp_uplift_field.npz"),
            "baseline_driver_height": artifact(OLD / "lp_lem.npy"),
            "null_driver_height": artifact(NULL / "lp_lem.npy"),
            "carried_driver_height": artifact(NEW / "lp_lem.npy"),
        },
        "old_height_range_m": [float(a.min()), float(a.max())],
        "new_height_range_m": [float(b.min()), float(b.max())],
        "delta_range_m": [float(d.min()), float(d.max())],
        "delta_mean_m": float(d.mean()),
        "water_cells": int(wet.sum()),
        "water_max_abs_datum_error_m": float(np.max(np.abs(b[wet] - level[wet]))),
        "eligible_land_cells": int(land.sum()),
        "dry_shore_below_minimum_cells": int(below.sum()),
        "dry_shore_worst_shortfall_m": float(np.max(minimum[below] - b[below])) if below.any() else 0.0,
        "scope": "Review-only historical LP field with one carried source window; not final Stage C, full driver duration, or accepted terrain",
    }
    fig, axes = plt.subplots(1, 3, figsize=(15, 6.4), constrained_layout=True)
    extent = [0, 128 * metrics["cell_step_km_yx"][1], 0, 128 * metrics["cell_step_km_yx"][0]]
    for ax, data, title, vmin, vmax, cmap in (
        (axes[0], a, "Installed driver v43 · historical field", 0, 900, "terrain"),
        (axes[1], b, "Ported driver v44 · carried source", 0, 900, "terrain"),
        (axes[2], d, "Change in elevation (m)", 0, 600, "magma"),
    ):
        img = ax.imshow(data, origin="upper", extent=extent, cmap=cmap, vmin=vmin, vmax=vmax,
                        interpolation="nearest", aspect="equal")
        ax.contour(np.linspace(0, extent[1], 128), np.linspace(extent[3], 0, 128), wet,
                   levels=[0.5], colors="cyan", linewidths=0.8)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("East (km)")
        ax.set_ylabel("Northing from window south (km)")
        fig.colorbar(img, ax=ax, shrink=0.67, label="Elevation (m)" if ax != axes[2] else "Rise (m)")
    if below.any():
        yy, xx = np.where(below)
        axes[1].scatter((xx + 0.5) * metrics["cell_step_km_yx"][1],
                        extent[3] - (yy + 0.5) * metrics["cell_step_km_yx"][0],
                        s=9, facecolors="none", edgecolors="red", linewidths=0.55)
    fig.suptitle("Carrand feature-shore · native LP source-carry driver example", fontsize=15)
    fig.text(0.5, 0.015,
             "128 × 128 cells · local steps 2.25 km N–S × 1.68 km E–W · LP origin (3181, 3374) · center 41.917°N, 59.604°E · 5 driver steps · cyan = selected water boundary\n"
             f"Water datum exact on {metrics['water_cells']:,} cells; {metrics['dry_shore_below_minimum_cells']} dry-shore cells fall below the input minimum (worst {metrics['dry_shore_worst_shortfall_m']:.2f} m). Engineering evidence only.",
             ha="center", va="bottom", fontsize=9)
    output = AUDIT / "source_carry_driver_diff_v1.png"
    fig.savefig(output, dpi=150, facecolor="white")
    plt.close(fig)
    (AUDIT / "source_carry_driver_diff_v1.json").write_text(json.dumps(metrics, indent=2) + "\n",
                                                             encoding="utf-8", newline="\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
