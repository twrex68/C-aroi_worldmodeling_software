"""Scratch probe (2026-09-25): classify the residual depressions of an integrity test and draw their neighbourhoods
(Stage D, E, F heights; filled depth; class map; locked cells)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
RF = Path(__file__).resolve().parents[3] / "intermediates/rf1"
sp = Path(sys.argv[1]); slug = "lp"
rep = json.loads((sp / "int_win/integrity.json").read_text())
y0, x0 = rep["origin"]
zF = np.load(sp / "t_F/lp_elev_v17.npy").astype(np.float64); H, W = zF.shape
zD = np.load(sp / "t_D/lp_lem.npy").astype(np.float64)
zE = np.load(sp / "t_E/lp_glacial.npy").astype(np.float64)
zI = np.load(sp / "int_win/lp_elev_integrity.npy").astype(np.float64)
print("shapes", zF.shape, zD.shape, zE.shape)
P = np.load(RF / "partition_20260924_v17d_lp/lp_partition.npz")
sw = (slice(y0, y0 + H), slice(x0, x0 + W))
cls = P["cls"][sw]
l8 = np.load(RF / "l8_routing_20260924_v16_p2d_lp/lp_l8.npz", mmap_mode="r")
dk = np.asarray(l8["dest_kind"][sw])
aux = np.load(RF / "heights_v13_20260920_v3/lp_elev_v13_aux.npz")
prot = aux["protect"][sw] & np.uint8(0xBF)
def shade(z, f=1):
    gy, gx = np.gradient(z, 2000.0 * f, 1000.0 * f)
    return np.clip((0.7071 + 0.7071 * (gx * 0.7071 + gy * 0.7071)) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
tiles = []
for w in rep["after"]["worst"][:12]:
    cy, cx = w["y"] - y0, w["x"] - x0
    kind = int(dk[cy, cx])
    r = 70
    a0, a1, b0, b1 = max(cy - r, 0), min(cy + r, H), max(cx - r, 0), min(cx + r, W)
    row = []
    for z in (zD, zE, zF, zI):
        s = shade(z[a0:a1, b0:b1])
        rgb = (np.stack([s] * 3, -1) * 230).astype(np.uint8)
        wat = np.isin(cls[a0:a1, b0:b1], (0, 1, 2))
        rgb[wat] = (150, 180, 215)
        rgb[prot[a0:a1, b0:b1] > 0] = (rgb[prot[a0:a1, b0:b1] > 0] * 0.5 + np.array([120, 0, 0])).astype(np.uint8)
        im = Image.fromarray(rgb).resize(((b1 - b0) * 2, (a1 - a0) * 2), Image.NEAREST)
        row.append(im)
    c = np.bincount(cls[a0:a1, b0:b1].ravel(), minlength=13)
    print(w, "dk", kind, "cls hist", {i: int(v) for i, v in enumerate(c) if v}, "prot px", int((prot[a0:a1, b0:b1] > 0).sum()),
          "zD/zE/zF/zI at c", round(zD[cy, cx]), round(zE[cy, cx]), round(zF[cy, cx]), round(zI[cy, cx]))
    tiles.append((w, kind, row))
Wt = sum(im.width for im in tiles[0][2]) + 30
Ht = sum(t[2][0].height + 16 for t in tiles)
canvas = Image.new("RGB", (Wt, Ht), (30, 30, 30)); d = ImageDraw.Draw(canvas)
yy = 0
for w, kind, row in tiles:
    d.text((4, yy), f"({w['y']},{w['x']}) dk{kind} {w['area_km2']} km2 depth {w['max_depth_m']} m   D | E | F | integrity v1", fill=(255, 255, 0))
    xx = 0
    for im in row:
        canvas.paste(im, (xx, yy + 14)); xx += im.width + 10
    yy += row[0].height + 16
canvas.save(sp / "residual_probe.png")
