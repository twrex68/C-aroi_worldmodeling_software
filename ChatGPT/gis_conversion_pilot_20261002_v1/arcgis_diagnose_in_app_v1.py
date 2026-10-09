"""Collect ArcGIS reader diagnostics on fresh copies without modifying terrain."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import traceback

import arcpy
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "arcgis_diagnostics_20261003_v1"


def scalar(value):
    if isinstance(value, np.ndarray):
        value = value.item() if value.size == 1 else value.tolist()
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value


def probe(call, point, dtype):
    try:
        value = scalar(call())
        missing = value is None or str(value).lower() in ("nodata", "nan", "none", "")
        exact = missing if not point["valid"] else (
            not missing and np.asarray(float(value), dtype=dtype).item()
            == np.asarray(point["expected"], dtype=dtype).item())
        return {"value": value, "matches_native_cell": bool(exact)}
    except Exception:
        return {"error": traceback.format_exc(), "matches_native_cell": False}


def main():
    project = arcpy.mp.ArcGISProject("CURRENT")
    del project
    inputs = json.loads((OUT / "INPUTS.json").read_text(encoding="utf-8"))
    progress = OUT / "DIAGNOSTIC_PROGRESS.json"
    result = {"started_utc": datetime.now(timezone.utc).isoformat(),
              "execution_mode": "inside_arcgis_pro", "license": arcpy.ProductInfo(),
              "status": "running", "rasters": [], "final_acceptance": "pending"}
    with progress.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    (OUT / "arrays").mkdir()
    try:
        with arcpy.EnvManager(overwriteOutput=False, addOutputsToMap=False,
                              workspace=str(OUT), scratchWorkspace=str(OUT),
                              resamplingMethod="NEAREST"):
            for entry in inputs["rasters"]:
                row = {"file": entry["relative"]}
                try:
                    path = entry["path"]
                    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != entry["sha256"]:
                        raise ValueError("Input copy hash changed before diagnostic read")
                    raster = arcpy.Raster(path)
                    sr = raster.spatialReference
                    ex = raster.extent
                    row.update({"crs_type": sr.type, "crs": sr.exportToString(),
                                "radius_direct": sr.semiMajorAxis,
                                "radius_gcs": sr.GCS.semiMajorAxis,
                                "flattening_gcs": sr.GCS.flattening,
                                "sphere_passed": sr.GCS.semiMajorAxis == 10512070 and sr.GCS.flattening == 0,
                                "bounds": [ex.XMin, ex.YMin, ex.XMax, ex.YMax],
                                "shape": [raster.height, raster.width],
                                "mean_cell_size": [raster.meanCellWidth, raster.meanCellHeight],
                                "controls": []})
                    arrays = {}
                    sentinel = -999999.0 if np.dtype(entry["dtype"]).kind == "f" else 0
                    for name, read in (
                        ("raster_read", lambda: raster.read(nodata_to_value=sentinel)),
                        ("raster_to_numpy", lambda: arcpy.RasterToNumPyArray(raster, nodata_to_value=sentinel)),
                    ):
                        try:
                            # Capture native ArcGIS return values for offline grid analysis.
                            arrays[name] = np.squeeze(read())
                            row[name] = {"shape": list(arrays[name].shape), "dtype": str(arrays[name].dtype)}
                        except Exception:
                            row[name] = {"error": traceback.format_exc()}
                    if arrays:
                        array_path = OUT / "arrays" / (Path(path).stem + ".npz")
                        np.savez_compressed(array_path, **arrays)
                        row["arrays"] = str(array_path)
                    sx, sy = entry["native_cell_size"]
                    for point in entry["controls"]:
                        x, y = point["x"], point["y"]
                        p = {**point}
                        p["get_cell_17_digits"] = probe(
                            lambda: arcpy.management.GetCellValue(path, f"{x:.17g} {y:.17g}", "1").getOutput(0),
                            point, entry["dtype"])
                        p["raster_index"] = probe(lambda: raster[point["row"], point["col"]], point, entry["dtype"])
                        # Position the centre of an explicit one-cell request at the
                        # independently derived native pixel centre. Two footprints
                        # test whether results depend on the reader's sampling grid.
                        for label, fraction in (("centred_native_size", 1.0), ("centred_small_size", 0.05)):
                            cx, cy = sx * fraction, sy * fraction
                            p[label] = probe(lambda: raster.read(
                                origin_coordinate=(x - cx / 2, y + cy / 2),
                                ncols=1, nrows=1, cell_size=(cx, cy)), point, entry["dtype"])
                        if sr.type == "Geographic" and x > 180:
                            p["get_cell_wrapped_longitude"] = probe(
                                lambda: arcpy.management.GetCellValue(path, f"{x-360:.17g} {y:.17g}", "1").getOutput(0),
                                point, entry["dtype"])
                        row["controls"].append(p)
                    row["file_unchanged"] = hashlib.sha256(Path(path).read_bytes()).hexdigest() == entry["sha256"]
                    row["probe_matches"] = {key: sum(p[key]["matches_native_cell"] for p in row["controls"])
                                            for key in ("get_cell_17_digits", "raster_index", "centred_native_size", "centred_small_size")}
                    del raster
                except Exception:
                    row["error"] = traceback.format_exc()
                result["rasters"].append(row)
                progress.write_text(json.dumps(result, indent=2, default=scalar), encoding="utf-8")
                print("DIAG", row["file"], row.get("probe_matches", row.get("error")), flush=True)
        result["status"] = "completed"
    except BaseException:
        result["status"] = "failed"
        result["traceback"] = traceback.format_exc()
        raise
    finally:
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        progress.write_text(json.dumps(result, indent=2, default=scalar), encoding="utf-8")
        with (OUT / "DIAGNOSTIC_REPORT.json").open("x", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, default=scalar)
        print("Diagnostic report saved:", OUT / "DIAGNOSTIC_REPORT.json")


if __name__ == "__main__":
    main()
