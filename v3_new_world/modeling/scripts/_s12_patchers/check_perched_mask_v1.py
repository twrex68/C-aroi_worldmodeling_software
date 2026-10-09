"""Check (S12): the v4 perched-lake hold mask on each sheet's approved inputs, at 2x. Empty => v4 == v3 on that sheet."""
import sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
import cearoi_sheet_geom_v2 as SG
WC = 360.0 / 8192 * 183.416
for slug in sys.argv[1:]:
    P = np.load(SG.partition_path(slug)); cls, lake_id = P["cls"], P["lake_id"]
    z = np.load(SG.elev_path(slug))
    dy, dx = SG.sheet_geom(slug).mean_step_km(); px = 0.5 * (dy + dx)
    a_peak = 2.0 * 2.0 * 0.25 * WC
    band_px = int(np.ceil((a_peak * 1.25 + px) / min(dy, dx))) + 4
    tot = 0; per = {}
    for k in [int(v) for v in np.unique(lake_id) if v > 0]:
        mk = lake_id == k; ys, xs = np.nonzero(mk)
        s = (slice(max(0, ys.min() - band_px), ys.max() + band_px + 1), slice(max(0, xs.min() - band_px), xs.max() + band_px + 1))
        lvl = float(np.unique(z[s][mk[s]])[0])
        near = ndimage.distance_transform_edt(~mk[s]) <= band_px
        low = near & ~mk[s] & ~np.isin(cls[s], (0, 1, 3)) & (lake_id[s] == 0) & (z[s] <= lvl)
        per[k] = int(low.sum()); tot += per[k]
    print(slug, "perched-low px:", tot, per)
