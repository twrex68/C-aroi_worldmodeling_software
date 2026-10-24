"""Read-only diagnosis of the v46 native-source guard on a saved LP window."""

import argparse
import json
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("field_dir", type=Path)
    parser.add_argument("--group", type=int)
    args = parser.parse_args()
    table = json.loads((args.field_dir / "lp_uplift_table.json").read_text())
    if "verified_native_windows" in table:
        matches = [r for r in table["verified_native_windows"] if r["group_number"] == args.group]
        assert len(matches) == 1
        review = matches[0]
    else:
        review = table["verified_native_window"]
    y, x, h, w = review["window_yxhw"]
    s = np.s_[y:y + h, x:x + w]
    with np.load(args.field_dir / "lp_uplift_field.npz", allow_pickle=False) as f:
        wet = f["source_selected_water"][s]
        island = f["source_water_island"][s]
        cls = f["source_cls"][s]
        lake = f["source_lake_id"][s]
        surface = f["source_water_surface_m"][s]
        bed = f["source_water_bed_m"][s]
        depth = f["source_water_depth_m"][s]
        zs = f["z_start"][s].astype(np.float32)
        prot = f["protect"][s]
        outl_raw = f["outlets"][s].copy()
        bank = f["source_bank_active"][s]
        uplift = f["u_shape"][s]
    outl = outl_raw.copy()
    outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    edge = np.zeros((h, w), dtype=bool)
    edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    checks = {
        "wet_dtype_bool": wet.dtype == np.bool_,
        "island_dtype_bool": island.dtype == np.bool_,
        "wet_island_overlap": int(np.count_nonzero(wet & island)),
        "unprotected_wet_or_island": int(np.count_nonzero(~prot[wet | island])),
        "island_outlet_before_window_edge": int(np.count_nonzero(outl_raw[island])),
        "island_outlet_after_window_edge": int(np.count_nonzero(outl[island])),
        "island_on_window_edge": int(np.count_nonzero(island[0, :]) + np.count_nonzero(island[-1, :]) + np.count_nonzero(island[1:-1, 0]) + np.count_nonzero(island[1:-1, -1])),
        "non_island_edge_outlets_after_window_edge": int(np.count_nonzero(outl & edge & ~island)),
        "all_edge_cells": int(np.count_nonzero(edge)),
        "island_wrong_class": int(np.count_nonzero(cls[island] != 12)),
        "island_nonzero_lake": int(np.count_nonzero(lake[island] != 0)),
        "wet_nonfinite_surface": int(np.count_nonzero(~np.isfinite(surface[wet]))),
        "wet_or_island_nonfinite_bed": int(np.count_nonzero(~np.isfinite(bed[wet | island]))),
        "wet_nonfinite_depth": int(np.count_nonzero(~np.isfinite(depth[wet]))),
        "wet_depth_mismatch_gt_1e_6": int(np.count_nonzero(np.abs(surface[wet] - bed[wet] - depth[wet]) > 1e-6)),
        "wet_zstart_surface_mismatch_gt_1e_4": int(np.count_nonzero(np.abs(zs[wet].astype(np.float64) - surface[wet]) > 1e-4)),
        "bank_active": int(np.count_nonzero(bank)),
        "bank_protected": int(np.count_nonzero(bank & prot)),
        "bank_uplift_positive": int(np.count_nonzero(bank & (uplift > 0))),
        "unprotected_cells": int(np.count_nonzero(~prot)),
        "unprotected_positive_uplift": int(np.count_nonzero(~prot & (uplift > 0))),
        "source_classes": {str(int(v)): int(n) for v, n in zip(*np.unique(cls, return_counts=True))},
    }
    print(json.dumps({"schema": "lp-native-v46-guard-diagnostic-v1", "field": str(args.field_dir), "window_yxhw": [y, x, h, w], "checks": checks}, indent=2))


if __name__ == "__main__":
    main()
