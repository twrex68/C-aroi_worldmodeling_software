"""Measure saved ArcGIS renders against independently located native pixel centres."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
import rasterio

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "arcgis_visual_review_20261003_v1"
build_path = OUT / "BUILD_REPORT.json"
build = json.loads(build_path.read_text(encoding="utf-8"))
result = {"created_utc": datetime.now(timezone.utc).isoformat(),
          "build_report_sha256": hashlib.sha256(build_path.read_bytes()).hexdigest(),
          "method": "Map-frame pixel positions derive from saved camera bounds and the builder's page geometry; source positions derive from TIFF affine centres. Grayscale correlation is supplementary evidence, not equality of numerical terrain values.",
          "cases": []}
for case in build["cases"]:
    png = Path(case["render"])
    rgb = np.asarray(Image.open(png).convert("RGB"))
    height, width = rgb.shape[:2]
    with rasterio.open(OUT / "data" / case["file"]) as ds:
        values = ds.read(1)
        mask = ds.read_masks(1) > 0
        rr, cc = np.indices(values.shape)
        x, y = ds.transform * (cc + .5, rr + .5)
    xmin, ymin, xmax, ymax = case["camera_bounds"]
    # The builder creates an 8x6 inch page and a frame from (.15,.15) to (7.85,5.85).
    left, top = width * .15 / 8, height * .15 / 6
    fw, fh = width * 7.7 / 8, height * 5.7 / 6
    px = np.floor(left + (x - xmin) / (xmax - xmin) * fw).astype(int)
    py = np.floor(top + (ymax - y) / (ymax - ymin) * fh).astype(int)
    inside = (px >= 0) & (px < width) & (py >= 0) & (py < height)
    sample = np.full(values.shape, np.nan)
    sample[inside] = rgb[py[inside], px[inside], :].mean(axis=-1)
    use = mask & inside
    row = {"name": case["name"], "file": case["file"],
           "png_sha256": hashlib.sha256(png.read_bytes()).hexdigest(),
           "render_hash_matches_build": hashlib.sha256(png.read_bytes()).hexdigest() == case["render_sha256"],
           "image_dimensions": [width, height], "valid_source_cells": int(mask.sum()),
           "source_centres_inside_export": bool(inside.all()),
           "is_grayscale": bool(np.all(rgb[:,:,0] == rgb[:,:,1]) and np.all(rgb[:,:,0] == rgb[:,:,2]))}
    if use.any():
        row["source_min_max"] = [float(values[use].min()), float(values[use].max())]
        row["render_intensity_min_max_at_valid_centres"] = [float(sample[use].min()), float(sample[use].max())]
        if np.ptp(values[use]) > 0 and np.ptp(sample[use]) > 0:
            row["source_value_render_correlation"] = float(np.corrcoef(values[use], sample[use])[0,1])
        else:
            row["source_value_render_correlation"] = None
    invalid = ~mask & inside
    if invalid.any():
        row["masked_centres_white_share"] = float((sample[invalid] == 255).mean())
    if not mask.any():
        interior = rgb[int(np.ceil(top))+2:int(top+fh)-2, int(np.ceil(left))+2:int(left+fw)-2]
        row["expected_blank_frame_all_white"] = bool(np.all(interior == 255))
    result["cases"].append(row)
hashes = {row["name"]: row["png_sha256"] for row in result["cases"]}
result["maris_tiff_cog_png_identical"] = hashes["01_Maris_rotation"] == hashes["02_Maris_COG"]
result["master_vrt_relocated_png_identical"] = len({hashes[name] for name in ("12_Master_join", "13_VRT_join", "14_Relocated_VRT")}) == 1
result["all_render_hashes_match"] = all(row["render_hash_matches_build"] for row in result["cases"])
with (OUT / "RENDER_MEASUREMENTS_V1.json").open("x", encoding="utf-8") as handle:
    json.dump(result, handle, indent=2)
print(json.dumps(result, indent=2))
