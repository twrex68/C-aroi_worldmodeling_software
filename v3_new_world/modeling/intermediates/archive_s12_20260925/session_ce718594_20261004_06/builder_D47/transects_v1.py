"""
transects_v1.py -- [PROPOSED, builder_D47 scratch] straight radial transects (not azimuthally
averaged) from each stamp's centroid outward, 0-40 km, 16 compass directions. This avoids two
pitfalls found with the binned-radial-mean approach (site_diag_v1.py): (1) an unrelated coastline
within the search radius biasing a single "ring minimum" pixel, (2) azimuthal averaging hiding a
moat that is only present on the side of the stamp facing the raised plateau, diluted by sides
facing open coast.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
sys.path.insert(0, str(WS))
import lib_moat_v1 as M

SLUG = "alturasia"
d = M.load_candidate(SLUG, M.RF / "drainage_integrity_20261001_c2_alturasia" / "alturasia_elev_integrity.npy",
                      "partition_20260924_v17d_alturasia")
cls, elev, dy, dx = d["cls"], d["elev"], d["dy"], d["dx"]
lab, _ = M.stamp_components(cls, min_px=20)

SITES = [(4, "volcanic range (largest)", 11), (5, "region upland 40001", 83),
         (7, "island 25033", 16), (8, "island 25032", 19)]

N_DIR = 16
MAX_KM = 40.0
STEP_KM = 0.5


def transect(cy, cx, bearing_deg, max_km, step_km):
    n = int(max_km / step_km)
    dists = np.arange(1, n + 1) * step_km
    # physical direction: use dy (row km/px, N-S) and dx (col km/px, E-W) to convert km offsets to px
    theta = np.deg2rad(bearing_deg)
    dy_km = np.cos(theta) * dists   # north component
    dx_km = np.sin(theta) * dists   # east component
    rows = cy - dy_km / dy
    cols = cx + dx_km / dx
    vals = ndimage.map_coordinates(elev, [rows, cols], order=1, mode="constant", cval=np.nan)
    cls_along = ndimage.map_coordinates(cls.astype(np.float32), [rows, cols], order=0, mode="constant", cval=-1)
    return dists, vals, cls_along


for row, name, cid in SITES:
    comp_mask = lab == cid
    cy, cx = ndimage.center_of_mass(comp_mask)
    edge_elev = elev[comp_mask]
    base_guess = np.percentile(edge_elev, 10)

    fig, ax = plt.subplots(figsize=(8, 5))
    any_moat = []
    for k in range(N_DIR):
        bearing = k * 360.0 / N_DIR
        dists, vals, cls_along = transect(cy, cx, bearing, MAX_KM, STEP_KM)
        water_along = np.isin(cls_along, M.WATER_CODES)
        stamp_along = np.isin(cls_along, M.STAMP_CODES)
        # first non-stamp index (leaving the stamp along this ray)
        nz = np.where(~stamp_along & (cls_along >= 0))[0]
        if nz.size == 0:
            continue
        i0 = nz[0]
        seg_d = dists[i0:] - dists[i0]
        seg_v = vals[i0:].copy()
        seg_w = water_along[i0:]
        seg_v[seg_w] = np.nan  # do not let open water bias the local min
        ax.plot(seg_d, seg_v, lw=1, alpha=0.6, label=f"{bearing:.0f} deg" if k % 4 == 0 else None)
        # crude per-ray moat check: local min in 0-15km vs level at 15-25km (shorter far band so
        # small islands still have land coverage there; require >= 5 valid (non-water/off-map) samples)
        seg0_15 = seg_v[(seg_d <= 15)]
        seg15_25 = seg_v[(seg_d >= 15) & (seg_d <= 25)]
        if np.sum(~np.isnan(seg0_15)) < 5 or np.sum(~np.isnan(seg15_25)) < 5:
            continue
        dip = np.nanmin(seg0_15)
        far = np.nanmedian(seg15_25)
        any_moat.append((bearing, dip, far, far - dip))
    ax.axhline(base_guess, color="k", ls="--", lw=1, label=f"stamp p10 base={base_guess:.0f} m")
    ax.set_xlabel("distance from stamp edge along ray (km)")
    ax.set_ylabel("elevation (m)")
    ax.set_title(f"row{row} {name}: {N_DIR} straight radial transects (water masked)")
    ax.legend(fontsize=6, ncol=2)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(WS / "figs" / f"transects_row{row}.png", dpi=130)
    plt.close(fig)

    print(f"\nrow{row} {name}  centroid=({cy:.0f},{cx:.0f})  stamp p10 base={base_guess:.0f} m")
    for bearing, dip, far, delta in sorted(any_moat, key=lambda t: -t[3])[:6]:
        print(f"  bearing {bearing:5.0f} deg : 0-20km min={dip:7.1f} m   25-40km level={far:7.1f} m   rise-back={delta:7.1f} m")
