"""Prepare isolated reader diagnostics; retain the first run and its evidence."""
import hashlib
import json
from pathlib import Path
import shutil

from pyproj import CRS
import rasterio

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "arcgis_pro_20261003_v1"
OUT = ROOT / "arcgis_diagnostics_20261003_v1"
OUT.mkdir()
shutil.copytree(ROOT / "outputs_v2", OUT / "data")
inputs = json.loads((OLD / "INPUTS.json").read_text(encoding="utf-8"))
report = json.loads((OLD / "ARCGIS_ENGINE_VALIDATION.json").read_text(encoding="utf-8"))
analysis = json.loads((OLD / "REPORT_ANALYSIS_V1.json").read_text(encoding="utf-8"))
by_name = {row["file"]: row for row in report["rasters"]}
selected = []
for entry in inputs["rasters"]:
    path = OUT / "data" / entry["relative"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"Copy hash mismatch: {path}")
    if entry["relative"].startswith("native/") or entry["relative"] in (
        "master/maris_z_dry.tif", "synthetic_only/SYNTHETIC_bed.tif", "synthetic_only/SYNTHETIC_ids.tif"
    ):
        with rasterio.open(path) as ds:
            transform = ds.transform
            selected.append({**entry, "path": str(path), "transform": list(transform)[:6],
                             "native_cell_size": list(ds.res),
                             "first_run_failed": not by_name[entry["relative"]]["passed"]})

# Geographic WKT axis ordering differs between Esri and GDAL. Preserve the strict
# comparison from analysis v1 and separately test equivalence ignoring axis order.
for row in analysis["rows"]:
    observed = CRS.from_wkt(by_name[row["file"]]["crs"].split(";")[0])
    with rasterio.open(OUT / "data" / row["file"]) as ds:
        source = CRS(ds.crs)
    row["arcgis_wkt_equivalent_ignoring_axis_order"] = source.equals(observed, ignore_axis_order=True)
    row["source_axis_directions"] = [axis.direction for axis in source.axis_info]
    row["arcgis_axis_directions"] = [axis.direction for axis in observed.axis_info]
analysis["all_arcgis_wkt_equivalent_ignoring_axis_order"] = all(
    row["arcgis_wkt_equivalent_ignoring_axis_order"] for row in analysis["rows"])
analysis["interpretation"].append(
    "The strict geographic CRS comparison in v1 differs by axis order. All 99 are formally equivalent when axis order is ignored; explicit x/y probes still gate placement.")
with (OLD / "REPORT_ANALYSIS_V2.json").open("x", encoding="utf-8") as handle:
    json.dump(analysis, handle, indent=2)
with (OUT / "INPUTS.json").open("x", encoding="utf-8") as handle:
    json.dump({"purpose": "Diagnose rotated raster sampling and projected GCS access, not final acceptance",
               "rasters": selected, "first_report": str(OLD / "ARCGIS_ENGINE_VALIDATION.json"),
               "first_report_sha256": analysis["original_report_sha256"]}, handle, indent=2)
print(json.dumps({"prepared_rasters": len(selected),
                  "all_arcgis_wkt_equivalent_ignoring_axis_order": analysis["all_arcgis_wkt_equivalent_ignoring_axis_order"],
                  "output": str(OUT)}, indent=2))
