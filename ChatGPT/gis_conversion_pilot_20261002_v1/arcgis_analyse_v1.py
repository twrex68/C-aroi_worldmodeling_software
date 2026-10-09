"""Analyse preserved ArcGIS results without importing ArcPy or changing exports."""
import hashlib
import json
from pathlib import Path

import numpy as np
from pyproj import CRS
import rasterio

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "arcgis_pro_20261003_v1"
inputs = json.loads((RUN / "INPUTS.json").read_text(encoding="utf-8"))
report = json.loads((RUN / "ARCGIS_ENGINE_VALIDATION.json").read_text(encoding="utf-8"))
entries = {entry["relative"]: entry for entry in inputs["rasters"]}
analysis = {"original_report_sha256": hashlib.sha256((RUN / "ARCGIS_ENGINE_VALIDATION.json").read_bytes()).hexdigest(),
            "original_pass_count": sum(row["passed"] for row in report["rasters"]),
            "all_files_unchanged": all(row.get("file_unchanged") for row in report["rasters"]),
            "rows": []}
for row in report["rasters"]:
    entry = entries[row["file"]]
    parsed = CRS.from_wkt(row["crs"].split(";")[0])
    with rasterio.open(entry["path"]) as ds:
        transform = ds.transform
        item = {"file": row["file"], "original_passed": row["passed"],
                "transform": list(transform)[:6], "rotated": bool(transform.b or transform.d),
                "arcgis_wkt_crs_equivalent": ds.crs == rasterio.crs.CRS.from_wkt(parsed.to_wkt()),
                "arcgis_wkt_sphere_radius_m": parsed.ellipsoid.semi_major_metre,
                "arcgis_array_read": row.get("array_read"), "failed_controls": []}
        values = ds.read(1)
        mask = ds.read_masks(1) > 0
        for point in row.get("controls", []):
            if point["passed"]:
                continue
            failed = dict(point)
            try:
                observed = np.asarray(float(point["arcgis_value"]), dtype=entry["dtype"])
                matches = np.argwhere(mask & (values == observed))
                matches = sorted(matches.tolist(), key=lambda rc: (rc[0]-point["row"])**2 + (rc[1]-point["col"])**2)
                failed["nearest_source_matches"] = matches[:3]
                failed["nearest_offset_row_col"] = [matches[0][0]-point["row"], matches[0][1]-point["col"]] if matches else None
            except (ValueError, KeyError):
                failed["nearest_source_matches"] = []
            item["failed_controls"].append(failed)
        analysis["rows"].append(item)
analysis["all_arcgis_wkt_crs_equivalent"] = all(row["arcgis_wkt_crs_equivalent"] for row in analysis["rows"])
analysis["all_arcgis_wkt_radii_correct"] = all(row["arcgis_wkt_sphere_radius_m"] == 10512070 for row in analysis["rows"])
analysis["control_failed_files"] = sum(bool(row["failed_controls"]) for row in analysis["rows"])
analysis["failed_control_count"] = sum(len(row["failed_controls"]) for row in analysis["rows"])
analysis["interpretation"] = [
    "Projected sphere gate incorrectly queried SpatialReference.semiMajorAxis instead of SpatialReference.GCS.semiMajorAxis.",
    "Parsing ArcGIS's saved WKT is independent corroboration; confirm the GCS property in the next ArcGIS run.",
    "Rotated-array reads may use a different sampling grid. They are not evidence of changed TIFF pixels.",
    "Pixel-query discrepancies remain unresolved; no acceptance gate is waived and the original report remains unchanged.",
]
destination = RUN / "REPORT_ANALYSIS_V1.json"
with destination.open("x", encoding="utf-8") as handle:
    json.dump(analysis, handle, indent=2)
print(json.dumps({k: v for k, v in analysis.items() if k != "rows"}, indent=2))
for row in analysis["rows"]:
    if row["failed_controls"]:
        print(row["file"], [(p["row"], p["col"], p.get("nearest_offset_row_col")) for p in row["failed_controls"]])
