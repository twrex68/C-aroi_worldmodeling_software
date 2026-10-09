"""S13 W0.5 proof 1 -- native-cell hillshade plates of the CORE, control vs baseline, per stage, design overlaid.
No resampling: every crop is a direct native-cell slice (step ~1.17 km mean; 1.934 km row x 0.62-0.76 km col in this
window), shaded in place -- never upsampled past the native step (cearoi_diag_render_v3's own rule, applied here by
construction since we never resample at all).

The installed renderer cearoi_diag_render_v3.py could not be used: it does `from cearoi_diag_render_v1 import *`
(worker_A1's module) via a sys.path lookup for sibling scratch directories that do not exist in this installation
(only v2 survives, in scripts/_s12_patchers/scratch_archive/, and v1 is not present anywhere in the repo) -- a
missing-dependency failure recorded in the report, not something this builder can fix without installing/writing
into scripts/.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
SLUG = "ela_tarem"
CORE = {"y0": 7186, "x0": 3691, "h": 400, "w": 400}
CTX_Y0, CTX_X0 = 6556, 2365

design = json.loads((HERE / "control_design.json").read_text(encoding="utf-8"))


def hillshade(z, sy_km=1.9339523, sx_km=0.69, az=315.0, alt=45.0):
    gy, gx = np.gradient(z.astype(np.float64), sy_km * 1000.0, sx_km * 1000.0)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az_r, alt_r = np.deg2rad(az), np.deg2rad(alt)
    hs = np.sin(alt_r) * np.cos(slope) + np.cos(alt_r) * np.sin(slope) * np.cos(az_r - aspect)
    return np.clip(hs, 0, 1)


def core_crop_from_context(arr_context):
    y0 = CORE["y0"] - CTX_Y0; x0 = CORE["x0"] - CTX_X0
    return np.array(arr_context[y0:y0 + CORE["h"], x0:x0 + CORE["w"]], dtype=np.float64)


def draw_design_overlay(img_rgb):
    """img_rgb: HxWx3 uint8 at CORE resolution (origin CORE y0,x0). Draws the design centrelines."""
    im = Image.fromarray(img_rgb, "RGB")
    dr = ImageDraw.Draw(im)
    colors = {"trunk_valley_1": (30, 200, 255), "tributary_1": (120, 230, 255), "divide_1": (255, 60, 60)}
    for feat in design["features"]:
        pts = [(p["x"] - CORE["x0"], p["y"] - CORE["y0"]) for p in feat["centreline_native"]]
        if all(0 <= x < CORE["w"] and 0 <= y < CORE["h"] for x, y in pts):
            dr.line(pts, fill=colors.get(feat["id"], (255, 255, 0)), width=1)
    return np.array(im)


def save_hillshade(z_core, path, overlay=True):
    hs = hillshade(z_core)
    img = np.stack([hs, hs, hs], axis=-1)
    img = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    if overlay:
        img = draw_design_overlay(img)
    Image.fromarray(img, "RGB").save(path)


def save_diff(z_ctrl_core, z_base_core, path, vmax=None):
    d = z_ctrl_core - z_base_core
    m = vmax or max(1.0, np.abs(d).max())
    disp = np.clip((d / m) * 0.5 + 0.5, 0, 1)
    img = (disp * 255).astype(np.uint8)
    img_rgb = np.stack([img, img, img], axis=-1)
    img_rgb = draw_design_overlay(img_rgb)
    Image.fromarray(img_rgb, "RGB").save(path)


STAGE_SOURCES = [
    ("pre_raise_start", "outD_a", "outD_b", f"{SLUG}_lem_start.npy"),
    ("raw", "outD_a", "outD_b", f"{SLUG}_lem_raw.npy"),
    ("fitted", "outD_a", "outD_b", f"{SLUG}_lem.npy"),
    ("glacial", "glacial_a", "glacial_b", f"{SLUG}_glacial.npy"),
    ("integrity", "integrity_a", "integrity_b", f"{SLUG}_elev_integrity.npy"),
]


def main():
    made = []
    for name, da, db, fname in STAGE_SOURCES:
        pa, pb = HERE / da / fname, HERE / db / fname
        if not (pa.exists() and pb.exists()):
            print("skip (missing):", name, pa, pb)
            continue
        za = core_crop_from_context(np.load(pa, mmap_mode="r"))
        zb = core_crop_from_context(np.load(pb, mmap_mode="r"))
        p1 = HERE / f"plate_{name}_control_hillshade.png"
        p2 = HERE / f"plate_{name}_baseline_hillshade.png"
        p3 = HERE / f"plate_{name}_control_minus_baseline.png"
        save_hillshade(za, p1)
        save_hillshade(zb, p2)
        save_diff(za, zb, p3)
        made.extend([str(p1), str(p2), str(p3)])
        print("made plates for stage", name)
    print("TOTAL PLATES:", len(made))
    for m in made:
        print(" ", m)


if __name__ == "__main__":
    main()
