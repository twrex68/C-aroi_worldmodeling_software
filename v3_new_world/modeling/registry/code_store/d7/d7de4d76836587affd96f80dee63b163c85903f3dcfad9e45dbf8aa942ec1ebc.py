"""agent_B2 scratch: region / hill cells in the v6 run's domain, per candidate window; and a scan for hill-rich windows."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
R = RF / "mountain_lem_20260926_v6_ela_tarem"
dom = np.load(R / "ela_tarem_lem_domain.npy")
cls = P["cls"]; rid = F["region_id"]; ug = F["upl_group"]; ex = F["lem_extra"]
print("sheet", cls.shape, "domain", int(dom.sum()))
reg = (ug >= 40000) & dom
print("region cells in domain", int(reg.sum()))
for r in (1, 2, 3):
    m = reg & (rid == r)
    print(" region", r, int(m.sum()), "cls", {int(k): int(v) for k, v in zip(*np.unique(cls[m], return_counts=True))},
          "extra", int((m & ex).sum()))
# all region-id cells by domain
for r in (1, 2, 3):
    m = rid == r
    ys, xs = np.nonzero(m)
    print(" region", r, "all cells", int(m.sum()), "bbox y", ys.min(), ys.max(), "x", xs.min(), xs.max(), "in dom", int((m & dom).sum()), "groups", np.unique(ug[m & (ug > 0)])[:10])
for win in sys.argv[1:]:
    y0, x0, h, w = [int(v) for v in win.split(",")]
    s = (slice(y0, y0 + h), slice(x0, x0 + w))
    m = reg[s]
    print(f"== {win}: dom {int(dom[s].sum())} region-in-dom {int(m.sum())} region hills {int((m & (cls[s] == 6)).sum())} cls",
          {int(k): int(v) for k, v in zip(*np.unique(cls[s][m], return_counts=True))}, "rid", {int(k): int(v) for k, v in zip(*np.unique(rid[s][m], return_counts=True))})
# scan: 450x450 windows maximizing region hills for region 3 and region 1
for r in (3, 1):
    hm = (reg & (rid == r) & (cls == 6)).astype(np.float64)
    rm = (reg & (rid == r)).astype(np.float64)
    ii = hm.cumsum(0).cumsum(1); jj = rm.cumsum(0).cumsum(1)
    best = []
    for y0 in range(0, cls.shape[0] - 450, 50):
        for x0 in range(0, cls.shape[1] - 450, 50):
            def S(A):
                y1, x1 = y0 + 449, x0 + 449
                v = A[y1, x1]
                if y0 > 0: v -= A[y0 - 1, x1]
                if x0 > 0: v -= A[y1, x0 - 1]
                if y0 > 0 and x0 > 0: v += A[y0 - 1, x0 - 1]
                return v
            best.append((S(ii), S(jj), y0, x0))
    best.sort(reverse=True)
    print("region", r, "top windows (hills, region px, y0, x0):", [tuple(int(v) for v in b) for b in best[:8]])
