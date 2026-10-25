"""Bounded Earth taper reference for the reused H13 profile helper.

REUSE CHECK: uses the saved NOAA ETOPO Hawaii window and lib_moat_v2's
unchanged radial profile decision; no new DEM or profile model is generated.
This 1D transect tests only ordinary taper, not a full-shape classification.
"""
import argparse
from pathlib import Path

import numpy as np
from scipy import ndimage

import lib_moat_v2 as moat
from s13_complete_v1 import _atomic_write_json, sha256_file

ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
if a.out.exists():
    raise SystemExit("REFUSED: output exists")
source = Path(__file__).resolve().parents[1] / "intermediates/rf1/etopo2022_windows_20260924_v1/hawaii_big_island.npz"
with np.load(source) as src:
    lat, lon, z = src["lat"], src["lon"], src["z"]
    lat_line = 19.479
    lon_line = np.linspace(-155.70, -155.90, 20)
    iy = np.full(20, (lat[0] - lat_line) / (lat[0] - lat[1]))
    ix = (lon_line - lon[0]) / (lon[1] - lon[0])
    if iy.min() < 0 or iy.max() >= z.shape[0] or ix.min() < 0 or ix.max() >= z.shape[1]:
        raise ValueError("Earth transect leaves the saved ETOPO window")
    heights = ndimage.map_coordinates(z, [iy, ix], order=1, mode="nearest")
distance_km = (lon_line[0] - lon_line) * 111.2 * np.cos(np.deg2rad(lat_line))
test = moat._moat_from_profile(distance_km, heights, margin_m=30.0)
result = {"source_sha256": sha256_file(source), "source": "NOAA ETOPO2022 saved Hawaii window",
          "site": "Mauna Loa west-flank natural taper", "latitude_deg": lat_line,
          "longitude_start_end_deg": [float(lon_line[0]), float(lon_line[-1])],
          "sample_count": len(heights), "distance_km": [round(float(v), 3) for v in distance_km],
          "height_m": [round(float(v), 2) for v in heights],
          "seaward_upsteps": int(np.sum(np.diff(heights) > 0)), "h13_profile_result": test}
_atomic_write_json(a.out / "report.json", result)
print(result["h13_profile_result"])
