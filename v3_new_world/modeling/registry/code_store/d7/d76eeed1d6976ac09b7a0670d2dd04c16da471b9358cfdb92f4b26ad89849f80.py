"""agent C scratch: v15 vs v16 Stage C targets on a window (native px). python look_field16.py <v16 field dir> y0 x0 h w tag"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
OUT = Path(__file__).resolve().parent
d16 = Path(sys.argv[1]); y0, x0, h, w = (int(v) for v in sys.argv[2:6]); tag = sys.argv[6]
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
F16 = np.load(d16 / "ela_tarem_uplift_field.npz"); F15 = np.load(RF / "uplift_field_20260926_v4_ela_tarem" / "ela_tarem_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz"); cls = P["cls"][sw]; lid = P["lake_id"][sw]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
wat = np.isin(cls, (0, 1, 2)) | (lid > 0)


def ramp(v, lo, hi):
    t = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
    k = [(0.0, (48, 18, 59)), (0.2, (70, 100, 220)), (0.4, (40, 180, 200)), (0.6, (120, 220, 90)), (0.8, (250, 190, 40)), (1.0, (180, 20, 10))]
    return np.stack([np.interp(t, [a for a, _ in k], [c[i] for _, c in k]) for i in range(3)], -1).astype(np.uint8)


ims = []
m = F16["region_m"][sw]
a = ramp(m, 0, 1); a[wat] = (120, 160, 205); a[cls == 5] = (0, 0, 0); ims.append(a)
for F in (F15, F16):
    t = F["upl_type"][sw]; pk = F["upl_peak"][sw].astype(np.float64)
    b = ramp(np.where(t == 2, pk - zr, 0.0), 0, 2500); b[wat] = (120, 160, 205); b[cls == 5] = (0, 0, 0); ims.append(b)
cv = Image.new("RGB", (3 * w + 20, h + 20), (255, 255, 255))
for i, im in enumerate(ims):
    cv.paste(Image.fromarray(im), (i * (w + 10), 20))
ImageDraw.Draw(cv).text((4, 4), f"{tag} {y0},{x0}: v16 membership | v15 peak rise | v16 peak rise (0..2500 m); lones black", fill=(0, 0, 0))
cv.save(OUT / f"look16_{tag}_{y0}_{x0}.png")
