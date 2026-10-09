"""Norway reference panel: hillshade of the ETOPO window, block-averaged DOWN to the ET plate's own effective
km/px (never upsampled past native -- the same "coarser axis wins" principle the project's own renderer v3
docstring states for F101, applied here by hand since v3 itself cannot be imported -- see plate_lib.py's
docstring), so the two panels show comparable physical-scale texture rather than Norway's much finer native
30 arc-sec grid blown up or the model's coarser grid invented detail. "Equal footprint" per the brief is read as
equal EFFECTIVE RESOLUTION (km/cell), not equal total frame area -- the Norway window (~500x330 km) is genuinely
much smaller than the ET district (~2500x1500 km bbox); its own scale bar makes that explicit on the plate.
"""
import json

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import ws_common as C
import plate_lib as PL


def make_norway_panel(target_km_per_px, measure):
    nw = np.load(C.RF / "etopo2022_windows_20260924_v1" / "norway_fjords.npz")
    z = nw["z"].astype(np.float32); lat = nw["lat"]; lon = nw["lon"]
    land = z > 0.0
    dlat = abs(float(lat[1] - lat[0])); dlon = abs(float(lon[1] - lon[0]))
    dy_km = dlat * C.EARTH_KM_PER_DEG
    dx_km = float(np.mean(C.EARTH_KM_PER_DEG * np.cos(np.radians(lat)))) * dlon
    fy = max(1, int(round(target_km_per_px / dy_km)))
    fx = max(1, int(round(target_km_per_px / dx_km)))
    H, W = z.shape
    Hd, Wd = H // fy, W // fx
    zc = z[:Hd * fy, :Wd * fx].reshape(Hd, fy, Wd, fx).mean(axis=(1, 3))
    landc = land[:Hd * fy, :Wd * fx].reshape(Hd, fy, Wd, fx).mean(axis=(1, 3)) > 0.5
    step_km_y, step_km_x = fy * dy_km, fx * dx_km
    img = PL.base_hillshade_rgb(np.where(landc, zc, 0.0), landc, 0.5 * (step_km_y + step_km_x))
    # resample the block-averaged (non-square-pixel) array to SQUARE pixels at target_km_per_px, so the panel's
    # displayed aspect ratio matches true physical shape (block-averaging alone leaves fy*dy_km != fx*dx_km in
    # general -- Norway's dy/dx native steps are not equal, 0.93 vs ~0.44-0.49 km)
    phys_h_km, phys_w_km = H * dy_km, W * dx_km
    Hd2 = max(1, int(round(phys_h_km / target_km_per_px)))
    Wd2 = max(1, int(round(phys_w_km / target_km_per_px)))
    im = Image.fromarray(img).resize((Wd2, Hd2), Image.BILINEAR)
    step_km = target_km_per_px
    sx, sy = Wd2 / Wd, Hd2 / Hd
    d = ImageDraw.Draw(im)
    # draw the 25km generalized coastline + candidate fjord mouths from measure_report, downscaled
    sc = measure["norway"]["scales"]["25.0"]
    pts = [(x_ / fx * sx, y_ / fy * sy) for x_, y_ in zip(sc["polyline_x"], sc["polyline_y"])]
    if len(pts) > 1:
        d.line(pts, fill=(210, 20, 20), width=1)
    for hd in sc["heads"]:
        xx, yy = hd["x_local"] / fx * sx, hd["y_local"] / fy * sy
        d.ellipse([xx - 3, yy - 3, xx + 3, yy + 3], outline=(0, 120, 0), width=2)
    Hd = Hd2
    bar_px = 50.0 / step_km
    d.line([(8, Hd - 14), (8 + bar_px, Hd - 14)], fill=(0, 0, 0), width=3)
    d.text((8, Hd - 12), "50 km", fill=(0, 0, 0))
    d.text((6, 4), f"Norway 59.5-64N 4.5-10.5E\n{step_km:.2f} km/px (ET-matched)\n"
                     f"{sc['n_heads']} candidate fjord mouths, mean spacing {sc['spacing_km']['mean']} km "
                     f"(CV {sc['spacing_km']['cv']})", fill=(0, 0, 0))
    return im
