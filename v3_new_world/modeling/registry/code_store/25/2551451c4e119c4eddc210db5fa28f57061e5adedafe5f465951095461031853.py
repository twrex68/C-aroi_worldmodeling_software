"""agent_B2 scratch: a 450x450 window holding the most old lone-cluster cells (type 2, 10000 <= group < 40000) in the v6
domain, for a side check that B1 / B2 leave the 'fine' lone-cluster uplands fine."""
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
dom = np.load(RF / "mountain_lem_20260926_v6_ela_tarem" / "ela_tarem_lem_domain.npy")
ug = F["upl_group"]; ut = F["upl_type"]
lc = (dom & (ut == 2) & (ug >= 10000) & (ug < 40000)).astype(np.float64)
reg = (dom & (ug >= 40000)).astype(np.float64)
dm = dom.astype(np.float64)
ii = lc.cumsum(0).cumsum(1); jj = reg.cumsum(0).cumsum(1); dd = dm.cumsum(0).cumsum(1)


def S(A, y0, x0):
    y1, x1 = y0 + 449, x0 + 449
    v = A[y1, x1]
    if y0 > 0: v -= A[y0 - 1, x1]
    if x0 > 0: v -= A[y1, x0 - 1]
    if y0 > 0 and x0 > 0: v += A[y0 - 1, x0 - 1]
    return v


best = []
for y0 in range(0, lc.shape[0] - 450, 50):
    for x0 in range(0, lc.shape[1] - 450, 50):
        best.append((S(ii, y0, x0), S(jj, y0, x0), S(dd, y0, x0), y0, x0))
best.sort(reverse=True)
for b in best[:8]:
    y0, x0 = b[3], b[4]
    gs = np.unique(ug[y0:y0 + 450, x0:x0 + 450][lc[y0:y0 + 450, x0:x0 + 450] > 0])
    print("lone-cluster px %d, region px %d, domain px %d at y0 %d x0 %d, groups %s" % (b[0], b[1], b[2], y0, x0, gs.tolist()))
