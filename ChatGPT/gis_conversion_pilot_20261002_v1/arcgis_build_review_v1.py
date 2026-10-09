"""Create a separate ArcGIS review project and render representative pilot maps."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import traceback

import arcpy

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "arcgis_visual_review_20261003_v1"
CASES = [
    ("01_Maris_rotation", "native/maris_terrain_surface.tif", "Rotated native terrain"),
    ("02_Maris_COG", "native/maris_terrain_surface_cog.tif", "Same terrain in COG; compare with map 01"),
    ("03_Polnaria_terrain", "native/polnaria_terrain_surface.tif", "South-polar azimuthal equidistant"),
    ("04_Polnaria_pole", "native/polnaria_south_pole_surface.tif", "Native terrain around the south pole"),
    ("05_Kal_Torith_north", "native/kal_torith_north_tip_surface.tif", "Retain native land above 84.375 degrees north"),
    ("06_Sil_Eterna", "native/lp_sil_eterna_negative_land_surface.tif", "Negative dry-land elevations remain valid"),
    ("07_Sironia", "native/sironia_terrain_surface.tif", "Rotated terrain near the longitude seam"),
    ("08_Seam_classes", "native/sironia_longitude_wrap_class.tif", "Zero is a valid marine class across 360 degrees"),
    ("09_Seam_mask", "native/sironia_longitude_wrap_surface.tif", "EXPECTED BLANK: all cells are masked marine placeholders"),
    ("10_Synthetic_BigTIFF", "synthetic_only/SYNTHETIC_bed.tif", "SYNTHETIC: negative values, zero and a masked patch"),
    ("11_Synthetic_IDs", "synthetic_only/SYNTHETIC_ids.tif", "SYNTHETIC: zero and IDs 254/255 are valid"),
    ("12_Master_join", "master/tile_join_z_dry.tif", "Master grid tile boundary"),
    ("13_VRT_join", "vrt/join.vrt", "Compare with map 12"),
    ("14_Relocated_VRT", "relocation_check/join.vrt", "Relative paths; compare with maps 12 and 13"),
]


def main():
    # Authorize through the open application without changing its project.
    current = arcpy.mp.ArcGISProject("CURRENT")
    del current
    OUT.mkdir()
    shutil.copytree(ROOT / "outputs_v2", OUT / "data")
    (OUT / "renders").mkdir()
    first_inputs = json.loads((ROOT / "arcgis_pro_20261003_v1/INPUTS.json").read_text(encoding="utf-8"))
    for entry in first_inputs["rasters"]:
        if hashlib.sha256((OUT / "data" / entry["relative"]).read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Review copy hash mismatch: {entry['relative']}")
    record = {"started_utc": datetime.now(timezone.utc).isoformat(),
              "status": "building", "install": arcpy.GetInstallInfo(),
              "license": arcpy.ProductInfo(), "cases": [], "visual_inspection": "pending"}
    destination = OUT / "BUILD_REPORT.json"
    try:
        with arcpy.EnvManager(overwriteOutput=False, addOutputsToMap=False,
                              workspace=str(OUT), scratchWorkspace=str(OUT),
                              resamplingMethod="NEAREST"):
            project = arcpy.mp.CreateArcGISProject(str(OUT), "Cearoi_Pilot_Review", False)
            record["project"] = project.filePath
            for name, relative, purpose in CASES:
                case = {"name": name, "file": relative, "purpose": purpose}
                try:
                    path = OUT / "data" / relative
                    raster = arcpy.Raster(str(path))
                    sr = raster.spatialReference
                    m = project.createMap(name, "MAP")
                    # Remove defaults only from this newly created review map.
                    for default in m.listLayers():
                        m.removeLayer(default)
                    m.spatialReference = sr
                    layer = m.addDataFromPath(str(path))
                    layer.name = purpose
                    if layer.isBroken:
                        raise RuntimeError("Review layer is broken")
                    try:
                        sym = layer.symbology
                        sym.updateColorizer("RasterStretchColorizer")
                        sym.colorizer.stretchType = "MinimumMaximum"
                        sym.colorizer.gamma = 1.0
                        layer.symbology = sym
                    except Exception:
                        case["style_note"] = traceback.format_exc()
                    layout = project.createLayout(8, 6, "INCH", name)
                    polygon = arcpy.Polygon(arcpy.Array([
                        arcpy.Point(.15, .15), arcpy.Point(.15, 5.85),
                        arcpy.Point(7.85, 5.85), arcpy.Point(7.85, .15), arcpy.Point(.15, .15)]))
                    frame = layout.createMapFrame(polygon, m, name)
                    frame.camera.setExtent(raster.extent)
                    frame.camera.scale *= 1.05
                    m.defaultCamera = frame.camera
                    render = OUT / "renders" / (name + ".png")
                    layout.exportToPNG(str(render), resolution=128)
                    extent = frame.camera.getExtent()
                    case.update({"render": str(render), "render_sha256": hashlib.sha256(render.read_bytes()).hexdigest(),
                                 "map_crs": m.spatialReference.exportToString(),
                                 "sphere_radius_m": m.spatialReference.GCS.semiMajorAxis,
                                 "camera_bounds": [extent.XMin, extent.YMin, extent.XMax, extent.YMax],
                                 "created_and_exported": True})
                    del raster
                except Exception:
                    case.update({"created_and_exported": False, "error": traceback.format_exc()})
                record["cases"].append(case)
                project.save()
                destination.write_text(json.dumps(record, indent=2), encoding="utf-8")
                print("RENDER", name, case["created_and_exported"], flush=True)
            record["all_tiff_copies_unchanged"] = all(
                hashlib.sha256((OUT / "data" / e["relative"]).read_bytes()).hexdigest() == e["sha256"]
                for e in first_inputs["rasters"])
            record["all_cases_exported"] = all(c["created_and_exported"] for c in record["cases"])
            record["status"] = "completed"
    except BaseException:
        record["status"] = "failed"
        record["error"] = traceback.format_exc()
        raise
    finally:
        record["finished_utc"] = datetime.now(timezone.utc).isoformat()
        destination.write_text(json.dumps(record, indent=2), encoding="utf-8")
        print("Review report:", destination)
        if record.get("project"):
            print("Review project:", record["project"])


if __name__ == "__main__":
    main()
