"""Exploration (agent C, scratch): a look at candidate windows -- record tint, classes, v15 upland groups, province labels,
protected cells. python look_window.py y0 x0 h w"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S)); sys.path.insert(0, str(S / "_s12_patchers" / "scratch_2026-09-25"))
from render_phys import tint_shade  # noqa: E402

RF = S.parent / "intermediates/rf1"
OUT = Path(__file__).resolve().parent
y0, x0, h, w = (int(v) for v in sys.argv[1:5])
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
F = np.load(RF / "uplift_field_20260926_v4_ela_tarem" / "ela_tarem_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
cls = P["cls"][sw]; lid = P["lake_id"][sw]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
L = np.load(OUT / "et_provinces_recomputed.npz")
lab = L["lab"][sw]; core = L["core"][sw]
ut = F["upl_type"][sw]; ug = F["upl_group"][sw]; prot = F["protect"][sw]; um = F["upl_mean"][sw]
wat = np.isin(cls, (0, 1, 2)) | (lid > 0)
a = tint_shade(zr, wat, 1.75)
pal = np.random.default_rng(3).integers(40, 230, (4096, 3)).astype(np.uint8)
b = np.full((h, w, 3), 235, np.uint8)
b[cls == 12] = (215, 225, 200); b[cls == 6] = (170, 140, 90); b[cls == 5] = (120, 60, 40); b[cls == 4] = (80, 80, 80); b[wat] = (120, 160, 205)
b[prot & ~wat] = (230, 30, 200)
c = np.full((h, w, 3), 235, np.uint8)
c[ut == 2] = pal[ug[ut == 2] % 4096]
c[wat] = (120, 160, 205)
d = np.full((h, w, 3), 235, np.uint8)
d[lab > 0] = pal[(lab[lab > 0] * 37) % 4096]
d[core] = (d[core] * 0.6).astype(np.uint8)
d[wat] = (120, 160, 205)
ims = [Image.fromarray(x) for x in (a, b, c, d)]
cv = Image.new("RGB", (4 * w + 30, h + 30), (255, 255, 255))
for i, im in enumerate(ims):
    cv.paste(im, (i * (w + 10), 30))
dr = ImageDraw.Draw(cv)
dr.text((4, 4), f"window {y0},{x0} {h}x{w}: record tint | classes (magenta protected) | v15 upl groups (type 2) | provinces (cores darker)", fill=(0, 0, 0))
cv.save(OUT / f"look_{y0}_{x0}.png")
ids = np.unique(lab[lab > 0])
print("labels in window", ids.tolist())
print("v15 groups", {int(g): int((ug == g).sum()) for g in np.unique(ug[ut == 2])})
print("protected land px", int((prot & ~wat).sum()), "record range", float(zr.min()), float(zr.max()))
