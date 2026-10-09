"""R138: register the red-circled 4-lake system against the R127/R128 routing ledger plate (staged at
Review/overlays and ai output/S13_routing/4 lake system.png, confirmed identical composition to the author's
3.webp), convert its lat/lon extent to LP native coordinates via the LP sheet's own affine geometry (refit
transform rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json, axis-aligned, no rotation/reflection)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
LEDGER = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\overlays and ai output\S13_routing\4 lake system.png")

im = Image.open(LEDGER).convert("RGB")
arr = np.array(im)
r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
red = (r > 200) & (g < 80) & (b < 80)
ys, xs = np.nonzero(red)
circle_px = dict(y0=int(ys.min()), y1=int(ys.max()), x0=int(xs.min()), x1=int(xs.max()))
print("red circle pixel bbox:", circle_px)

# calibration (from r138_find_grid2.py): col 164=20E, col 1354=100E; row 177=80N, row 1373=0N (equator)
lon_per_px = (100 - 20) / (1354 - 164)
lat_per_px = (0 - 80) / (1373 - 177)


def px_to_lonlat(px, py):
    lon = 20 + (px - 164) * lon_per_px
    lat = 80 + (py - 177) * lat_per_px
    return lon, lat


lon0, lat0 = px_to_lonlat(circle_px["x0"], circle_px["y0"])  # top-left px -> (west, north)
lon1, lat1 = px_to_lonlat(circle_px["x1"], circle_px["y1"])  # bottom-right px -> (east, south)
print(f"circle lat/lon: lat {lat1:.3f} to {lat0:.3f} (N),  lon {lon0:.3f} to {lon1:.3f} (E)")

# LP sheet affine (from the refit transform, axis-aligned, confirmed by subagent research):
LAT0, LAT_SLOPE = 81.64451043376789, -0.01224271357854434
LON0 = 17.288883
LON_SLOPE = (118.104978 - 17.288883) / 8191  # per-column slope from the corner values


def lonlat_to_native(lon, lat):
    y = (lat - LAT0) / LAT_SLOPE
    x = (lon - LON0) / LON_SLOPE
    return y, x

ny0, nx0 = lonlat_to_native(lon0, lat0)   # NW corner -> smaller y, smaller x
ny1, nx1 = lonlat_to_native(lon1, lat1)   # SE corner -> larger y, larger x
print(f"LP native bbox from red circle: y {ny0:.1f} - {ny1:.1f}   x {nx0:.1f} - {nx1:.1f}")

# cross-check against known lake locations in the LP partition
part = np.load(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1\partition_20260924_v17d_lp\lp_partition.npz")
lake_id_arr = part["lake_id"]
for lid in range(1, 6):
    m = lake_id_arr == lid
    if m.any():
        lys, lxs = np.nonzero(m)
        inside = (lys.min() >= ny0 - 50 and lys.max() <= ny1 + 50 and lxs.min() >= nx0 - 50 and lxs.max() <= nx1 + 50)
        print(f"  lake {lid}: native y{lys.min()}-{lys.max()} x{lxs.min()}-{lxs.max()}  -- inside circle bbox (+-50px tol)? {inside}")

result = dict(ledger_file=str(LEDGER), circle_px=circle_px, circle_lonlat=dict(lon0=lon0, lon1=lon1, lat0=lat0, lat1=lat1),
              lp_native_bbox=dict(y0=ny0, y1=ny1, x0=nx0, x1=nx1))
(RET / "code" / "r138_red_circle_registration.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
