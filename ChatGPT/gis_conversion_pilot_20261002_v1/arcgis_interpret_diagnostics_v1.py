"""Compare observed ArcGIS samples with an independent north-up grid model."""
import hashlib
import json
from pathlib import Path

from affine import Affine
import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "arcgis_diagnostics_20261003_v1"
inputs = json.loads((OUT / "INPUTS.json").read_text(encoding="utf-8"))
report_path = OUT / "DIAGNOSTIC_REPORT.json"
report = json.loads(report_path.read_text(encoding="utf-8"))
entries = {entry["relative"]: entry for entry in inputs["rasters"]}
result = {"diagnostic_report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
          "model": "north-up bounding rectangle, ArcGIS mean cell size, nearest source cell by inverse affine",
          "rasters": []}

def compare_point(observed, expected, valid, dtype):
    missing = observed is None or str(observed).lower() in ("nodata", "nan", "none", "")
    if not valid:
        return missing
    if missing:
        return False
    try:
        return bool(np.asarray(float(observed), dtype=dtype).item() == expected)
    except (ValueError, TypeError):
        return False

for row in report["rasters"]:
    entry = entries[row["file"]]
    with rasterio.open(entry["path"]) as ds:
        source = ds.read(1)
        source_mask = ds.read_masks(1) > 0
        inverse = ~ds.transform
    x0, y0, x1, y1 = row["bounds"]
    sx, sy = row["mean_cell_size"]
    h, w = row["shape"]
    rr, cc = np.indices((h, w))
    source_c, source_r = inverse * (x0 + (cc + .5) * sx, y1 - (rr + .5) * sy)
    source_c, source_r = np.floor(source_c).astype(int), np.floor(source_r).astype(int)
    inside = (source_c >= 0) & (source_c < source.shape[1]) & (source_r >= 0) & (source_r < source.shape[0])
    mask = np.zeros((h, w), dtype=bool)
    mask[inside] = source_mask[source_r[inside], source_c[inside]]
    sentinel = -999999.0 if source.dtype.kind == "f" else 0
    predicted = np.full((h, w), sentinel, dtype=source.dtype)
    predicted[mask] = source[source_r[mask], source_c[mask]]
    record = {"file": row["file"], "sphere_passed": row["sphere_passed"],
              "file_unchanged": row["file_unchanged"], "controls": len(row["controls"]),
              "centred_native_size_exact": all(p["centred_native_size"]["matches_native_cell"] for p in row["controls"]),
              "centred_small_size_exact": all(p["centred_small_size"]["matches_native_cell"] for p in row["controls"]),
              "arrays": {}, "get_cell_grid_model": []}
    with np.load(row["arrays"], allow_pickle=False) as arrays:
        for name in arrays.files:
            observed = arrays[name]
            equal = observed == predicted
            record["arrays"][name] = {"shape": list(observed.shape),
                                      "grid_model_equal_cells": int(equal.sum()),
                                      "cells": int(equal.size), "grid_model_exact": bool(equal.all()),
                                      "grid_model_valid_values_exact": bool(np.array_equal(observed[mask], predicted[mask])),
                                      "grid_model_invalid_values_exact": bool(np.array_equal(observed[~mask], predicted[~mask]))}
    for p in row["controls"]:
        target_c, target_r = int(np.floor((p["x"]-x0)/sx)), int(np.floor((y1-p["y"])/sy))
        nc, nr = inverse * (x0+(target_c+.5)*sx, y1-(target_r+.5)*sy)
        nc, nr = int(np.floor(nc)), int(np.floor(nr))
        valid = 0 <= nr < source.shape[0] and 0 <= nc < source.shape[1] and bool(source_mask[nr, nc])
        value = source[nr, nc].item() if valid else None
        observed = p["get_cell_17_digits"].get("value")
        record["get_cell_grid_model"].append({"native_row_col": [p["row"], p["col"]],
                                              "model_source_row_col": [nr, nc],
                                              "model_value": value, "observed_value": observed,
                                              "model_matches_observed": compare_point(observed, value, valid, source.dtype),
                                              "query_matches_native_cell": p["get_cell_17_digits"]["matches_native_cell"]})
    result["rasters"].append(record)
result["summary"] = {
    "rasters": len(result["rasters"]),
    "controls": sum(row["controls"] for row in result["rasters"]),
    "all_centred_native_size_exact": all(row["centred_native_size_exact"] for row in result["rasters"]),
    "all_centred_small_size_exact": all(row["centred_small_size_exact"] for row in result["rasters"]),
    "all_sphere_checks_passed": all(row["sphere_passed"] for row in result["rasters"]),
    "all_files_unchanged": all(row["file_unchanged"] for row in result["rasters"]),
    "array_grid_models_exact": sum(test["grid_model_exact"] for row in result["rasters"] for test in row["arrays"].values()),
    "array_grid_models_tested": sum(len(row["arrays"]) for row in result["rasters"]),
    "get_cell_grid_models_exact": sum(p["model_matches_observed"] for row in result["rasters"] for p in row["get_cell_grid_model"]),
}
with (OUT / "GRID_INTERPRETATION_V1.json").open("x", encoding="utf-8") as handle:
    json.dump(result, handle, indent=2)
print(json.dumps(result["summary"], indent=2))
for row in result["rasters"]:
    if not all(t["grid_model_exact"] for t in row["arrays"].values()) or not all(p["model_matches_observed"] for p in row["get_cell_grid_model"]):
        print(row["file"], row["arrays"], "unexplained queries", [p for p in row["get_cell_grid_model"] if not p["model_matches_observed"]])
