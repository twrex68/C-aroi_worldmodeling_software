"""Consolidate two preserved ArcGIS runs without rewriting their results."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIRST = ROOT / "arcgis_pro_20261003_v1"
DIAG = ROOT / "arcgis_diagnostics_20261003_v1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


first = read(FIRST / "ARCGIS_ENGINE_VALIDATION.json")
entries = {row["relative"]: row for row in read(FIRST / "INPUTS.json")["rasters"]}
crs_checks = {row["file"]: row for row in read(FIRST / "REPORT_ANALYSIS_V2.json")["rows"]}
diagnostic = read(DIAG / "DIAGNOSTIC_REPORT.json")
grid = read(DIAG / "GRID_INTERPRETATION_V1.json")
grid_rows = {row["file"]: row for row in grid["rasters"]}
diagnostic_rows = {row["file"]: row for row in diagnostic["rasters"]}
evidence_files = [FIRST / "ARCGIS_ENGINE_VALIDATION.json", FIRST / "IN_APP_SESSION_V1.json",
                  FIRST / "REPORT_ANALYSIS_V2.json", DIAG / "DIAGNOSTIC_REPORT.json",
                  DIAG / "GRID_INTERPRETATION_V1.json"]
result = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "scope": "Small frozen pilot raster reader checks; not terrain acceptance or desktop visual acceptance",
    "status": "not_yet_evaluated",
    "install": first["install"],
    "license": first["license"],
    "execution_mode": "inside_arcgis_pro",
    "evidence": [{"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in evidence_files],
    "rasters": [],
    "compatibility_notes": [
        "ArcGIS default array reads of rotated native TIFFs use a north-up bounding grid. Array indexes are not native TIFF indexes.",
        "GetCellValue samples that north-up grid. Twelve tested queries return an adjacent native pixel or NoData at an edge; this is a reproducible reader behaviour, not changed source data.",
        "Read exact native point values with Raster.read using an explicit one-cell request centred at the independently derived native pixel centre and nearest-neighbour resampling.",
        "Projected sphere properties must be accessed through SpatialReference.GCS. The first harness's direct semiMajorAxis test was invalid on Polnaria.",
        "Coordinate systems are equivalent ignoring WKT axis order; explicit x/y control tests verify placement. Do not substitute an Earth CRS.",
        "Standalone ArcPy licence initialization remains unresolved. The in-application Basic licence was used for both successful executions.",
        "No export or source terrain was repaired or resampled. North-up sampled arrays were diagnostic outputs only.",
    ],
    "desktop_visual_acceptance": "pending",
    "qgis_acceptance": "pending",
}
for old in first["rasters"]:
    name = old["file"]
    entry = entries[name]
    row = {"file": name, "original_gate_passed": old["passed"],
           "crs_equivalent_ignoring_axis_order": crs_checks[name]["arcgis_wkt_equivalent_ignoring_axis_order"],
           "sphere_wkt_correct": crs_checks[name]["arcgis_wkt_sphere_radius_m"] == 10512070,
           "original_file_unchanged": old["file_unchanged"],
           "original_read_dtype_preserved": old["array_read"].get("dtype") == entry["dtype"]}
    if name in grid_rows:
        g = grid_rows[name]
        d = diagnostic_rows[name]
        row.update({"evidence_run": "diagnostic_v1", "sphere_api_correct": g["sphere_passed"],
                    "controls": g["controls"],
                    "native_point_values_and_masks_exact": g["centred_native_size_exact"] and g["centred_small_size_exact"],
                    "full_array_values_and_masks_match_reported_grid": all(t["grid_model_exact"] for t in g["arrays"].values()),
                    "query_sampling_behaviour_explained": all(p["model_matches_observed"] for p in g["get_cell_grid_model"]),
                    "diagnostic_read_dtypes_preserved": all(d[key]["dtype"] == entry["dtype"] for key in ("raster_read", "raster_to_numpy")),
                    "diagnostic_file_unchanged": g["file_unchanged"]})
    else:
        a = old["array_read"]
        row.update({"evidence_run": "original_v1", "sphere_api_correct": old["sphere_passed"],
                    "controls": len(old["controls"]),
                    "native_point_values_and_masks_exact": old["control_values_and_masks_passed"],
                    "full_array_values_and_masks_match_reported_grid": a.get("same_shape") is True and a.get("valid_values_exact") is True and a.get("invalid_cells_sentinel") in (True, None),
                    "query_sampling_behaviour_explained": True})
    row["passed"] = all(value for key, value in row.items() if isinstance(value, bool) and key != "original_gate_passed")
    result["rasters"].append(row)
result["sphere_distance"] = first["sphere"]
result["vrt"] = first["vrt"]
result["diagnostic_summary"] = grid["summary"]
result["raster_count"] = len(result["rasters"])
result["passed_rasters"] = sum(row["passed"] for row in result["rasters"])
result["control_count"] = sum(row["controls"] for row in result["rasters"])
result["all_engine_checks_resolved"] = all(row["passed"] for row in result["rasters"]) and first["sphere"]["passed"] and all(row["passed"] for row in first["vrt"])
result["status"] = "reader_checks_pass_with_documented_sampling_behaviour" if result["all_engine_checks_resolved"] else "unresolved"
with (ROOT / "ARCGIS_READER_ACCEPTANCE_V1.json").open("x", encoding="utf-8") as handle:
    json.dump(result, handle, indent=2)
print(json.dumps({key: result[key] for key in ("status", "raster_count", "passed_rasters", "control_count", "all_engine_checks_resolved")}, indent=2))
