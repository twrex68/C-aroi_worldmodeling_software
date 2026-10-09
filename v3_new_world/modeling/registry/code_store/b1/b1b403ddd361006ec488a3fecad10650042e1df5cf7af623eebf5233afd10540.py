"""agent C scratch: an LP look (native px): classes + province cores, reference upland groups, v16 membership, reference
and v16 target peak rise. python look_lp.py y0 x0 h w tag"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SC))
import c1_rough_provinces_v1 as RP  # noqa: E402

RF = SC.parent / "intermediates/rf1"
AC = Path(__file__).resolve().parent
y0, x0, h, w = (int(v) for v in sys.argv[1:5]); tag = sys.argv[5]
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
P = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz"); cls = P["cls"][sw]; lid = P["lake_id"][sw]
zr = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
F16 = np.load(AC / "stageC_v16_all_lp" / "lp_uplift_field.npz"); FR = np.load(RF / "uplift_field_20260926_v4_lp" / "lp_uplift_field.npz")
PV = RP.recompute("lp"); lab = PV["lab"][sw]; core = PV["core"][sw]
wat = np.isin(cls, (0, 1, 2)) | (lid > 0)


def ramp(v, lo, hi):
    t = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
    k = [(0.0, (48, 18, 59)), (0.2, (70, 100, 220)), (0.4, (40, 180, 200)), (0.6, (120, 220, 90)), (0.8, (250, 190, 40)), (1.0, (180, 20, 10))]
    return np.stack([np.interp(t, [a for a, _ in k], [c[i] for _, c in k]) for i in range(3)], -1).astype(np.uint8)


pal = np.random.default_rng(3).integers(40, 230, (65536, 3)).astype(np.uint8)
a = np.full((h, w, 3), 235, np.uint8)
a[cls == 12] = (215, 225, 200); a[cls == 6] = (170, 140, 90); a[cls == 5] = (120, 60, 40); a[cls == 4] = (80, 80, 80); a[cls == 11] = (150, 150, 150); a[wat] = (120, 160, 205)
e = core & ~ndimage.binary_erosion(core); a[e] = (255, 0, 0)
b = np.full((h, w, 3), 235, np.uint8); tR = FR["upl_type"][sw]; gR = FR["upl_group"][sw]
b[tR > 0] = pal[gR[tR > 0] % 65536]; b[wat] = (120, 160, 205); b[cls == 4] = (60, 60, 60)
c = ramp(F16["region_m"][sw], 0, 1); c[wat] = (120, 160, 205); c[cls == 5] = (0, 0, 0); c[cls == 4] = (60, 60, 60)
d = ramp(np.where(tR == 2, FR["upl_peak"][sw].astype(np.float64) - zr, 0.0), 0, 2500); d[wat] = (120, 160, 205); d[cls == 5] = (0, 0, 0); d[cls == 4] = (60, 60, 60)
t16 = F16["upl_type"][sw]
f = ramp(np.where(t16 == 2, F16["upl_peak"][sw].astype(np.float64) - zr, 0.0), 0, 2500); f[wat] = (120, 160, 205); f[cls == 5] = (0, 0, 0); f[cls == 4] = (60, 60, 60)
ims = [a, b, c, d, f]
cv = Image.new("RGB", (len(ims) * (w + 8), h + 22), (255, 255, 255))
for i, im in enumerate(ims):
    cv.paste(Image.fromarray(im), (i * (w + 8), 22))
ImageDraw.Draw(cv).text((4, 4), f"LP {tag} {y0},{x0} {h}x{w}: classes+cores(red) | reference upland groups | v16 membership | reference peak rise | v16 peak rise (0..2500)", fill=(0, 0, 0))
cv.save(AC / f"look_lp_{tag}_{y0}_{x0}.png")
ids = np.unique(lab[lab > 0]); inv = {v["label"]: k for k, v in PV["patches"].items()}
print("provinces in view", [inv.get(int(i), int(i)) for i in ids])
print("reference groups", {int(g): int((gR == g).sum()) for g in np.unique(gR[tR == 2])})
print("reference upl types", {int(t): int((tR == t).sum()) for t in np.unique(tR)}, "v16 types", {int(t): int((t16 == t).sum()) for t in np.unique(t16)})
