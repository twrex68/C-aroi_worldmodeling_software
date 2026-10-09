"""l01: per sheet -- shape, class counts (fjord / lake / channel), the native frame (step lengths, skew) at corners."""
import sys
from pathlib import Path
import numpy as np

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_s12_sheet_geom_v2 as SG
from c1_island_areas_v1 import PART, RF

for slug in PART:
    P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
    cls, lid = P["cls"], P["lake_id"]
    H, W = cls.shape
    g = SG.sheet_geom(slug, H, W)
    cnt = np.bincount(cls.ravel(), minlength=13)
    out = []
    for (y, x) in ((0, 0), (0, W - 1), (H - 1, 0), (H - 1, W - 1), (H // 2, W // 2)):
        f = g.geom_grid(np.array([float(y)]), np.array([float(x)]))
        A = np.array([[f["gyy"][0, 0], f["gyx"][0, 0]], [f["gxy"][0, 0], f["gxx"][0, 0]]], np.float64)
        ly, lx = np.hypot(A[0, 0], A[1, 0]), np.hypot(A[0, 1], A[1, 1])
        cosang = (A[0, 0] * A[0, 1] + A[1, 0] * A[1, 1]) / (ly * lx)
        sv = np.linalg.svd(A, compute_uv=False)
        out.append((round(ly, 4), round(lx, 4), round(float(np.degrees(np.arccos(cosang))), 2), round(float(sv[-1]), 4)))
    print(slug, g.kind, (H, W), "fjord", int(cnt[1]), "lake", int(cnt[2]), "lake_id>0", int((lid > 0).sum()), "channel", int(cnt[3]),
          "lake_id on non-2", int(((lid > 0) & (cls != 2)).sum()), "frames (ly, lx, angle, smin):", out, flush=True)
