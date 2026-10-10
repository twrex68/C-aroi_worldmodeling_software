"""Read-only: share of each sheet's land AREA in shoreline cells (land with a 4-neighbour non-land),
area-weighted with the production per-row area. Half of it ~ the area swing of a +-1/2-cell coastline
placement uncertainty."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
import cearoi_sheet_geom_v2 as SG
RF = ROOT / "v3_new_world/modeling/intermediates/rf1"
tot_land = tot_coast = 0.0
for s in ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran",
          "kethara", "lp", "maris", "sironia"]:
    z = np.load(RF / f"partition_20260924_v17b_{s}/{s}_partition.npz", allow_pickle=False)
    land = z["land_final"]
    H, W = land.shape
    g = SG.sheet_geom(s)
    edge = np.zeros_like(land)
    edge[1:] |= ~land[:-1]; edge[:-1] |= ~land[1:]; edge[:, 1:] |= ~land[:, :-1]; edge[:, :-1] |= ~land[:, 1:]
    coast = land & edge
    la = lc = 0.0
    for y0 in range(0, H, 1024):
        yy, xx = np.mgrid[y0:min(H, y0 + 1024), 0:W]
        A = g.area_km2(yy.astype(np.float64), xx.astype(np.float64))
        A = np.broadcast_to(A, yy.shape)
        la += float(A[land[y0:y0 + 1024]].sum()); lc += float(A[coast[y0:y0 + 1024]].sum())
    tot_land += la; tot_coast += lc
    print(f"{s:16s} land {la:12,.0f} km2  shoreline-cell share {100*lc/la:5.2f}%  (+-1/2 cell => +-{50*lc/la:4.2f}%)")
print(f"{'ALL TEN':16s} land {tot_land:12,.0f} km2  shoreline-cell share {100*tot_coast/tot_land:5.2f}%")
