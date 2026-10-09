"""Scratch exploration (agent_I): look at Pantal on Sironia's Stage D surface."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

SCR = Path(__file__).resolve().parent
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import cearoi_native_geom_v1 as G
RF = PROJ / "intermediates/rf1"

slug = "sironia"
lem = RF / "mountain_lem_20260927_v1_sironia"
fld = RF / "uplift_field_20260927_v1_sironia"
part = RF / "partition_20260924_v17b_sironia"
z = np.load(lem / f"{slug}_lem.npy", mmap_mode="r")
dom = np.load(lem / f"{slug}_lem_domain.npy", mmap_mode="r")
F = np.load(fld / f"{slug}_uplift_field.npz")
P = np.load(part / f"{slug}_partition.npz")
nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
dy, dx = nt.mean_step_km()
print("step", dy, dx)
y0, y1, x0, x1 = 4300, 8100, 4900, 7900
sl = (slice(y0, y1), slice(x0, x1))
zc = np.asarray(z[sl], np.float64)
cls = P["cls"][sl]
ut = F["upl_type"][sl]; ug = F["upl_group"][sl]; rid = F["region_id"][sl]
d = np.asarray(dom[sl])
print("upl types", {int(k): int(v) for k, v in zip(*np.unique(ut, return_counts=True))})
g, n = np.unique(ug, return_counts=True)
print("groups", {int(k): int(v) for k, v in zip(g, n)})
print("dom share", d.mean(), "dom on land", d[cls != 0].mean())
# hillshade at 1/4
q = 4
zq = zc[::q, ::q]
gy, gx = np.gradient(zq, dy * 1000 * q, dx * 1000 * q)
az, alt = np.radians(315), np.radians(45)
slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
hs = np.clip(hs, 0, 1)
t = np.clip(zq / 2200.0, 0, 1)
rgb = np.stack([0.3 + 0.7 * t, 0.55 + 0.35 * t, 0.3 + 0.4 * t], -1) * (0.35 + 0.65 * hs[..., None])
wat = np.isin(cls[::q, ::q], (0, 1, 2))
rgb[wat] = (0.55, 0.7, 0.85)
im = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
# overlay unit boundaries
lab = np.where(ut == 3, ug, 0).astype(np.int64) * 10 + np.where((ut == 2) & (ug >= 40000), rid, 0)
lq = lab[::q, ::q]
edge = (lq != np.roll(lq, 1, 0)) | (lq != np.roll(lq, 1, 1))
im[edge & ~wat] = (255, 0, 0)
Image.fromarray(im).save(SCR / "pantal_overview.png")
# per-unit elevation
for name, m in (("contract", ut == 3), ("region5", rid == 5), ("region6", rid == 6), ("plain cls12", cls == 12), ("hill", cls == 6)):
    mm = m & (cls != 0)
    if mm.any():
        print(name, int(mm.sum()), np.percentile(zc[mm], [5, 25, 50, 75, 95]).round(0))
np.save(SCR / "pantal_z_q4.npy", zq.astype(np.float32))
