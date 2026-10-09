"""Scratch probe (2026-09-25): the 54,717 km2 unresolved basin of the integrity v2 window test at (2093, 5187)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import cearoi_erosion_v6 as E5
RF = Path(__file__).resolve().parents[3] / "intermediates/rf1"
sp = Path(sys.argv[1]); y0, x0 = 1000, 3300
zF = np.load(sp / "t_F/lp_elev_v17.npy").astype(np.float64); H, W = zF.shape
zD = np.load(sp / "t_D/lp_lem.npy").astype(np.float64)
zI = np.load(sp / "int2_win/lp_elev_integrity.npy").astype(np.float64)
bas = np.load(sp / "int2_win/lp_integrity_basins.npy")
sw = (slice(y0, y0 + H), slice(x0, x0 + W))
P = np.load(RF / "partition_20260924_v17d_lp/lp_partition.npz"); cls = P["cls"][sw]
rec = np.load(RF / "partition_20260924_v17d_lp/lp_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
bits = np.load(RF / "heights_v13_20260920_v3/lp_elev_v13_aux.npz")["protect"][sw]
cy, cx = 2093 - y0, 5187 - x0
r = 260
a0, a1, b0, b1 = max(cy - r, 0), min(cy + r, H), max(cx - r, 0), min(cx + r, W)
def shade(z):
    gy, gx = np.gradient(z, 2200.0, 1050.0)
    return np.clip((0.7071 + 0.7071 * (gx * 0.7071 + gy * 0.7071)) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
def tint(z):
    t = np.clip((z - 0) / 2500.0, 0, 1)
    return np.stack([80 + 170 * t, 140 + 60 * t, 70 + 120 * t], -1)
ims = []
for name, z in (("record", rec), ("D", zD), ("F", zF), ("integrity v2", zI)):
    zz = z[a0:a1, b0:b1]
    rgb = tint(zz) * (0.35 + 0.65 * shade(zz)[..., None])
    rgb[np.isin(cls[a0:a1, b0:b1], (0, 1, 2))] = (150, 180, 215)
    b = bits[a0:a1, b0:b1]
    rgb[(b & 8) > 0] = (200, 30, 30)       # rift rim
    rgb[(b & 32) > 0] = (250, 250, 0)      # pass
    rgb[(b & 16) > 0] = (0, 0, 0)          # cliff
    if name == "integrity v2":
        rgb[bas[a0:a1, b0:b1] == 3] = rgb[bas[a0:a1, b0:b1] == 3] * 0.5 + np.array([120, 0, 120])
    im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)); ImageDraw.Draw(im).text((4, 4), name, fill=(255, 255, 255))
    ims.append(im)
can = Image.new("RGB", (ims[0].width * 2 + 8, ims[0].height * 2 + 8))
for i, im in enumerate(ims):
    can.paste(im, ((i % 2) * (im.width + 8), (i // 2) * (im.height + 8)))
can.save(sp / "big_basin_probe.png")
m = bas == 3
lab, n = ndimage.label(m, np.ones((3, 3), bool))
k = lab[cy, cx] if lab[cy, cx] else np.bincount(lab[m]).argmax()
mm = lab == k
print("basin px", int(mm.sum()), "z range in basin (I)", zI[mm].min(), zI[mm].max(), "class hist", np.bincount(cls[mm], minlength=13))
ring = ndimage.binary_dilation(mm, np.ones((3, 3), bool)) & ~mm
print("rim (outside ring) min z", zI[ring].min(), "locked-bit rim px", int(((bits[ring] & 0xBF) > 0).sum()), "of", int(ring.sum()))
iy, ix = np.unravel_index(np.argmin(np.where(ring, zI, np.inf)), zI.shape)
print("lowest rim cell", iy + y0, ix + x0, "bits", bits[iy, ix], "cls", cls[iy, ix], "z", zI[iy, ix])
print("record in basin mean", rec[mm].mean(), "D", zD[mm].mean(), "F", zF[mm].mean())
