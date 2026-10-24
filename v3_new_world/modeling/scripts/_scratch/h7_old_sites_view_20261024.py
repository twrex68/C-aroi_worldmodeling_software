"""Internal H7 relief check on saved older LP lones 15, 228 and 95.

REUSE CHECK: reuses the saved integrity elevation, v17d partition, installed
sheet geometry and v50 component labelling. No producer or gate is duplicated.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage

scripts = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(scripts))
import cearoi_s12_sheet_geom_v1 as geom
import l3_mountain_lem_v50 as lem

rf = scripts.parent / "intermediates/rf1"
z = np.load(rf / "drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy", mmap_mode="r")
cls = np.load(rf / "partition_20260924_v17d_lp/lp_partition.npz")["cls"]
lab, _ = ndimage.label(cls == 5, lem.S8_)
obj = ndimage.find_objects(lab)
g = geom.sheet_geom("lp", *z.shape)
fig, axes = plt.subplots(1, 3, figsize=(15, 5), constrained_layout=True)
for ax, i, sy, sx, state in zip(axes, (15, 228, 95), (520, 3926, 1442),
                                (4196, 3410, 4948), ("unresolved", "unresolved", "clear")):
    s = obj[i - 1]
    y0, y1 = max(0, s[0].start - 15), min(z.shape[0], s[0].stop + 15)
    x0, x1 = max(0, s[1].start - 15), min(z.shape[1], s[1].stop + 15)
    zz = np.asarray(z[y0:y1, x0:x1], np.float64)
    mask = lab[y0:y1, x0:x1] == i
    dyk, dxk = g.step_at(sy, sx)
    gx, gy = np.gradient(zz, dxk, dyk)
    shade = np.clip(0.75 - (gx + gy) / 650.0, 0.15, 1.0)
    face = np.clip((zz - np.percentile(zz, 5)) /
                   max(np.percentile(zz, 95) - np.percentile(zz, 5), 1), 0, 1)
    rgb = plt.cm.terrain(face)[..., :3] * shade[..., None]
    ext = (0, zz.shape[1] * dxk, zz.shape[0] * dyk, 0)
    ax.imshow(rgb, extent=ext, origin="upper", aspect="equal")
    ax.contour(np.arange(zz.shape[1]) * dxk + dxk / 2,
               np.arange(zz.shape[0]) * dyk + dyk / 2,
               mask.astype(float), levels=[0.5], colors=["yellow"], linewidths=1)
    ax.plot((sx - x0 + 0.5) * dxk, (sy - y0 + 0.5) * dyk,
            marker="o", mfc="none", mec="red", ms=7)
    lat, lon = g.latlon(sy, sx)
    ax.set(title=f"Older LP lone {i} | {state}\n{lat:.2f}°N {lon:.2f}°E",
           xlabel="east-west km", ylabel="north-south km")
    ax.set_xlim(0, zz.shape[1] * dxk)
    ax.set_ylim(zz.shape[0] * dyk, 0)
fig.suptitle("Saved older LP integrity candidate: yellow lone mask; red saved summit | physical aspect", fontsize=13)
out = rf / "h7_old_lp_sites_diagnostic_20261024.png"
fig.savefig(out, dpi=150)
print(out)
