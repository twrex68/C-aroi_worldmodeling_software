"""
site_diag_v2_contours.py -- [PROPOSED, builder_D47 scratch] zoomed, narrow-band elevation +
isoline view per site, to make a ring valley visible against the base/foothill band specifically
(the v1 terrain colormap spans 0-4000+ m and can hide a <~300 m dip at the 1000-1800 m band).
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
sys.path.insert(0, str(WS))
import lib_moat_v1 as M

SLUG = "alturasia"
d = M.load_candidate(SLUG, M.RF / "drainage_integrity_20261001_c2_alturasia" / "alturasia_elev_integrity.npy",
                      "partition_20260924_v17d_alturasia")
cls, elev = d["cls"], d["elev"]

SITES = [(4, "volcanic range (largest)", 1921, 3135), (5, "region/lone-cluster upland 40001", 5182, 3872),
         (7, "island 25033", 2764, 3251), (8, "island 25032", 2741, 2821)]

for row, name, y, x in SITES:
    half = 200
    y0, y1, x0, x1 = y - half, y + half, x - half, x + half
    crop = elev[y0:y1, x0:x1]
    crop_cls = cls[y0:y1, x0:x1]
    stampc = np.isin(crop_cls, M.STAMP_CODES)
    water = np.isin(crop_cls, M.WATER_CODES)

    # pick a band around the stamp's own base level so the moat (if any) falls inside the color range
    base_guess = np.percentile(crop[stampc], 10) if stampc.any() else np.percentile(crop[~water], 10)
    lo = max(0, base_guess - 500)
    hi = base_guess + 700

    fig, ax = plt.subplots(figsize=(7, 7))
    im = ax.imshow(np.clip(crop, lo, hi), cmap="viridis", vmin=lo, vmax=hi)
    plt.colorbar(im, ax=ax, label=f"elevation (m), clipped to [{lo:.0f},{hi:.0f}]", shrink=0.8)
    cs = ax.contour(crop, levels=np.arange(np.floor(lo / 100) * 100, hi, 100), colors="white", linewidths=0.5, alpha=0.7)
    ax.clabel(cs, inline=True, fontsize=6, fmt="%d")
    ax.contour(stampc, levels=[0.5], colors="red", linewidths=1.5)
    ax.contour(water, levels=[0.5], colors="cyan", linewidths=1.0)
    ax.set_title(f"row{row} {name}\nnarrow-band view, base~{base_guess:.0f} m  [red=stamp, cyan=water, white=100 m isolines]")
    ax.axis("off")
    fig.tight_layout()
    fname = WS / "figs" / f"site_row{row}_{SLUG}_band.png"
    fig.savefig(fname, dpi=140)
    plt.close(fig)
    print("wrote", fname, "band", lo, hi)
