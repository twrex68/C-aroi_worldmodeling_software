"""Compare the generic source carry with the preserved five-window pilot operator."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
GENERIC = ROOT / "v3_new_world/modeling/scripts/l3_source_support_v1.py"
PILOT = Path(__file__).with_name("carrand_source_support_v2.py")
PACKS = ROOT / "ChatGPT/world_model/evidence/carrand_source_carry_v3.work"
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


def proof():
    generic = module(GENERIC, "source_generic")
    pilot = module(PILOT, "source_pilot")
    results = []
    for name in NAMES:
        manifest = PACKS / f"{name}_support.json"
        meta = json.loads(manifest.read_text(encoding="utf-8"))
        old = pilot.load_pack(manifest, meta["shape"], meta["origin_yx"])
        registered = PACKS / f"{name}_terrain_source_support.json"
        new = generic.load_pack(registered, (7572, 8192), meta["origin_yx"])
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
        results.append({"window": name, "shape": list(shape), "plain_cells": br["plain_cells"],
                        "feature_cells": br["feature_cells"], "water_cells": br["selected_water_cells"],
                        "arrays_elementwise_exact": True, "actual_generic_loader": True})
    return {"schema": "generic-source-carry-window-proof-v1", "windows": results,
            "scope": "Source carry with real support windows and deterministic feature fixture; not full Stage C or driver output"}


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
