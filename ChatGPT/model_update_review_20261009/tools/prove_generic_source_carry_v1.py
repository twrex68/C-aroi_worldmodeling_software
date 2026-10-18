"""Compare the generic source carry with the preserved five-window pilot operator."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
GENERIC = ROOT / "v3_new_world/modeling/scripts/l3_source_support_v1.py"
PILOT = Path(__file__).with_name("carrand_source_support_v2.py")
PACKS = ROOT / "ChatGPT/world_model/evidence/carrand_source_carry_v3.work"
MASK = ROOT / "ChatGPT/world_model/evidence/carrand_individual_masks_v1.work/individual_lakes_candidate_v1.npz"
MASK_CONTROL = ROOT / "ChatGPT/world_model/evidence/carrand_individual_masks_v1.work/worker.json"
NAMES = ("carrand_shore", "wuran_shore", "osul_shore", "saral_shore", "carrand_feature_shore")
RENAMED = {
    "carrand_reference_m": "source_reference_m",
    "carrand_plain_datum_m": "source_plain_datum_m",
    "carrand_plain_active": "source_plain_active",
    "carrand_feature_shift_m": "source_feature_shift_m",
    "carrand_selected_water": "source_selected_water",
    "carrand_support_active": "source_support_active",
}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def proof():
    generic = module(GENERIC, "source_generic")
    pilot = module(PILOT, "source_pilot")
    results = []
    mask_control = json.loads(MASK_CONTROL.read_text(encoding="utf-8"))
    y0, y1, x0, x1 = mask_control["crop_bbox_y0_y1_x0_x1"]
    with np.load(MASK, allow_pickle=False) as data:
        lake_id = data["water_feature_id"]
    if lake_id.shape != (y1-y0, x1-x0):
        raise AssertionError("Approved mask crop registration changed")
    coverage = np.zeros(lake_id.shape, np.uint8)
    for name in NAMES:
        manifest = PACKS / f"{name}_support.json"
        meta = json.loads(manifest.read_text(encoding="utf-8"))
        old = pilot.load_pack(manifest, meta["shape"], meta["origin_yx"])
        registered = PACKS / f"{name}_terrain_source_support.json"
        new = generic.load_pack(registered, (7572, 8192), meta["origin_yx"])
        py, px = new["origin_yx"]
        h, w = new["selected_water"].shape
        if py < y0 or py+h > y1 or px < x0 or px+w > x1:
            raise AssertionError(f"{name}: outside approved mask crop")
        coverage[py-y0:py-y0+h, px-x0:px-x0+w] += new["selected_water"].astype(np.uint8)
        for key, value in old.items():
            if isinstance(value, np.ndarray) and not np.array_equal(value, new[key]):
                raise AssertionError(f"{name}: registered payload changed {key}")
        if (new["land_floor_m"], new["height_cap_m"]) != (500.0, 8424.0):
            raise AssertionError(f"{name}: floor/cap policy changed")
        shape = tuple(meta["shape"])
        reference = old["baseline_base_m"].copy()
        cls = np.full(shape, 12, np.uint8)
        cls[old["selected_water"]] = 1
        feature = old["eligible_land"] & ((np.indices(shape).sum(axis=0) % 5) == 0)
        cls[feature] = 4
        fields = {
            "z_start": reference.copy(), "ceiling": reference + 200,
            "upl_type": feature.astype(np.uint8), "lem_extra": np.zeros(shape, bool),
            "upl_mean": reference + 100, "upl_peak": reference + 150,
            "lone_target": np.zeros(shape, np.float32),
            "canyon_base": np.zeros(shape, np.float32),
            "canyon_h": np.zeros(shape, np.float32),
        }
        a, ar = pilot.rebase_stage_c(fields, reference, cls, old)
        b, br = generic.rebase_stage_c(fields, reference, cls, new)
        for key, value in a.items():
            counterpart = RENAMED.get(key, key)
            if not np.array_equal(value, b[counterpart]):
                raise AssertionError(f"{name}: {key} differs")
        if (ar["plain_cells"], ar["feature_cells"], ar["selected_water_cells"]) != (
            br["plain_cells"], br["feature_cells"], br["selected_water_cells"]
        ):
            raise AssertionError(f"{name}: count differs")
        results.append({"window": name, "manifest_sha256": sha256(registered),
                        "shape": list(shape), "plain_cells": br["plain_cells"],
                        "feature_cells": br["feature_cells"], "water_cells": br["selected_water_cells"],
                        "arrays_elementwise_exact": True, "actual_generic_loader": True})
    covered = coverage > 0
    census = {}
    for code in (1, 2, 3, 4, 5, 6):
        member = lake_id == code
        rows, cols = np.nonzero(member)
        census[str(code)] = {"approved_cells": int(rows.size),
                             "covered_cells": int(np.count_nonzero(member & covered)),
                             "missing_cells": int(np.count_nonzero(member & ~covered)),
                             "bbox_native_y0_y1_x0_x1": [int(rows.min()+y0), int(rows.max()+y0+1),
                                                          int(cols.min()+x0), int(cols.max()+x0+1)]}
    return {"schema": "generic-source-carry-window-proof-v2", "windows": results,
            "coverage": {"mask_sha256": sha256(MASK),
                         "crop_bbox_y0_y1_x0_x1": [y0, y1, x0, x1],
                         "unique_selected_water_cells": int(np.count_nonzero(covered)),
                         "overlap_cells": int(np.count_nonzero(coverage > 1)),
                         "outside_approved_mask_cells": int(np.count_nonzero(covered & (lake_id == 0))),
                         "by_water_code": census},
            "scope": "Actual generic loader and source parity plus original approved-mask coverage; not full Stage C or driver output"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="optional fresh JSON evidence path")
    args = ap.parse_args()
    result = proof()
    if args.out:
        destination = Path(args.out)
        if destination.exists():
            raise SystemExit(f"REFUSED: output exists: {destination}")
        destination.write_bytes((json.dumps(result, indent=2) + "\n").encode("utf-8"))
    print(json.dumps(result, indent=2))
