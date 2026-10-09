import sys
sys.path.insert(0, r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
import numpy as np
from scipy import ndimage
import lib_moat_v1 as M

SLUG = "alturasia"
ELEV = M.RF / "drainage_integrity_20261001_c2_alturasia" / "alturasia_elev_integrity.npy"
PART = "partition_20260924_v17d_alturasia"

d = M.load_candidate(SLUG, ELEV, PART)
cls, elev, dy, dx = d["cls"], d["elev"], d["dy"], d["dx"]
print("dy,dx km/px:", dy, dx)
lab, keep_ids = M.stamp_components(cls, min_px=20)
print("n stamp components kept:", len(keep_ids), "/ total labels", lab.max())

sites = [
    ("volcanic range (largest) [row4]", 1921, 3135),
    ("lone-cluster upland 40001 [row5]", 5182, 3872),
    ("island 25033 [row7]", 2764, 3251),
    ("island 25032 [row8]", 2741, 2821),
]
for name, y, x in sites:
    cid = int(lab[y, x])
    print(f"\n{name} @ (y={y},x={x}): cls={cls[y,x]} comp_id(at point)={cid}")
    if cid == 0:
        # search a growing window for the nearest stamp pixel
        for r in (5, 10, 20, 40, 80):
            y0, y1 = max(0, y - r), min(cls.shape[0], y + r + 1)
            x0, x1 = max(0, x - r), min(cls.shape[1], x + r + 1)
            sub = lab[y0:y1, x0:x1]
            if (sub != 0).any():
                ys, xs = np.nonzero(sub)
                dd = (ys - (y - y0)) ** 2 + (xs - (x - x0)) ** 2
                j = np.argmin(dd)
                cid = int(sub[ys[j], xs[j]])
                print(f"  nearest stamp component within {r}px: id={cid} at local offset dist_px={dd[j]**0.5:.1f}")
                break
    if cid != 0:
        size = int((lab == cid).sum())
        print(f"  component {cid} size_px={size} size_km2={size*dy*dx:.1f}")
