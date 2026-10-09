"""Record completed visual inspection of preserved ArcGIS map exports."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "arcgis_visual_review_20261003_v1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def evidence(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


build = read(OUT / "BUILD_REPORT.json")
measurements = read(OUT / "RENDER_MEASUREMENTS_V1.json")
reader = read(ROOT / "ARCGIS_READER_ACCEPTANCE_V1.json")
inputs = read(ROOT / "arcgis_pro_20261003_v1/INPUTS.json")
assert build["status"] == "completed" and build["all_cases_exported"]
assert measurements["all_render_hashes_match"]
assert measurements["maris_tiff_cog_png_identical"]
assert measurements["master_vrt_relocated_png_identical"]
assert reader["all_engine_checks_resolved"]
assert all(hashlib.sha256((OUT / "data" / e["relative"]).read_bytes()).hexdigest() == e["sha256"] for e in inputs["rasters"])
notes = {
    "01_Maris_rotation": "Rotated footprint and relief rendered without clipping; source-position intensity correlation corroborates orientation. Combed texture belongs to the frozen provisional source.",
    "02_Maris_COG": "PNG byte-identical to inspected ordinary TIFF render 01.",
    "03_Polnaria_terrain": "Polar projected terrain and rotated footprint visible; source-position comparison confirms orientation.",
    "04_Polnaria_pole": "South-pole window rendered with its native geometry; relief is neither flipped nor clipped in this view.",
    "05_Kal_Torith_north": "Northern land above the master's 84.375-degree limit is present. All masked source centres render white, with valid land retained.",
    "06_Sil_Eterna": "Negative-elevation dry land is displayed. Bright patches correspond to higher valid source values, not discarded negative land.",
    "07_Sironia": "Rotated diamond footprint and relief render in the native unwrapped longitude range.",
    "08_Seam_classes": "Valid zero-valued marine class is black across the full rotated footprint spanning 360 degrees; all 65,536 source centres render black.",
    "09_Seam_mask": "Expected all-masked marine surface is entirely blank inside the map frame; no false zero-elevation land appears.",
    "10_Synthetic_BigTIFF": "Synthetic signed gradient and masked corner cell display. All masked source centres render white.",
    "11_Synthetic_IDs": "Synthetic categorical stripe pattern retained. Render intensities match the 0-255 values exactly in correlation; white 255 is a valid class, confirmed by reader evidence.",
    "12_Master_join": "Terrain is continuous across the tested tile boundary, with no additional seam introduced by rendering.",
    "13_VRT_join": "PNG byte-identical to inspected master-join render 12.",
    "14_Relocated_VRT": "PNG byte-identical to inspected original VRT and master-join renders.",
}
by_name = {row["name"]: row for row in measurements["cases"]}
report = {
    "recorded_utc": datetime.now(timezone.utc).isoformat(),
    "status": "passed_for_14_exported_map_cases",
    "application": build["install"], "license": build["license"],
    "method": "Assistant inspected 11 unique PNG renders with the image viewer; 3 additional cases are byte-identical duplicates. Source-affine pixel-centre positions and grayscale measurements independently corroborate placement and masking.",
    "project": evidence(Path(build["project"])),
    "evidence": [evidence(OUT / "BUILD_REPORT.json"), evidence(OUT / "RENDER_MEASUREMENTS_V1.json"), evidence(ROOT / "ARCGIS_READER_ACCEPTANCE_V1.json")],
    "cases": [{"name": case["name"], "file": case["file"], "status": "passed",
               "observation": notes[case["name"]], "render": evidence(Path(case["render"])),
               "measurement": by_name[case["name"]]} for case in build["cases"]],
    "all_99_tiff_copies_still_unchanged": True,
    "scope_limits": [
        "Rendered map exports were reviewed; interactive project reopening, zooming, panning and layer toggling were not observed.",
        "Longitude-seam test uses a constant marine class and an all-masked surface. It proves footprint continuity and masking, not detailed land crossing the seam.",
        "GetCellValue does not automatically wrap equivalent longitudes into these native raster domains. Use the stored unwrapped longitude range for queries; normalized -180..180 aliases require explicit adjustment.",
        "Rotated native raster queries and arrays follow the ArcGIS sampling behaviour documented by the reader acceptance report.",
        "The source is provisional b1. This accepts tested conversion behaviour, not terrain quality, finished bathymetry, or production readiness.",
    ],
    "qgis": "not_yet_verified",
}
review_path = OUT / "VISUAL_REVIEW_V1.json"
with review_path.open("x", encoding="utf-8") as handle:
    json.dump(report, handle, indent=2)
status = {
    "recorded_utc": report["recorded_utc"],
    "status": "arcgis_reader_and_render_checks_pass_with_documented_usage_constraints",
    "reader_rasters": 99, "reader_control_points": 1002, "render_cases": 14,
    "reader_evidence": evidence(ROOT / "ARCGIS_READER_ACCEPTANCE_V1.json"),
    "render_evidence": evidence(review_path), "project": report["project"],
    "constraints": report["scope_limits"],
    "standalone_arcpy": "licence_initialization_unresolved; executed inside licensed ArcGIS Pro instead",
    "interactive_ui_smoke_test": "not_observed",
    "qgis": "pending",
    "production_conversion": "not_started; requires accepted source after medium, fjord and bathymetry sequence",
}
with (ROOT / "ARCGIS_PILOT_STATUS_V1.json").open("x", encoding="utf-8") as handle:
    json.dump(status, handle, indent=2)
print(json.dumps({"status": status["status"], "reader_rasters": 99, "render_cases": 14, "all_tiff_copies_unchanged": True}, indent=2))
