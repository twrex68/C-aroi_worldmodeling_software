"""agent_H: find ~400x400 windows inside a hill-kind region (read-only on the rollout arrays).
python find_windows.py <slug> <field gen> <lem gen> <group> [size]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug, fg, lg, grp = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
S = int(sys.argv[5]) if len(sys.argv) > 5 else 400
F = np.load(RF / fg / f"{slug}_uplift_field.npz")
upl = F["upl_type"]; ug = F["upl_group"]
reg = (upl == 2) & (ug == grp)
ys, xs = np.nonzero(reg)
print("region px", int(reg.sum()), "bbox y", int(ys.min()), int(ys.max()), "x", int(xs.min()), int(xs.max()))
tm = F["upl_mean"].astype(np.float64); tp = F["upl_peak"].astype(np.float64)
z = np.load(RF / lg / f"{slug}_lem.npy", mmap_mode="r")
dom = np.load(RF / lg / f"{slug}_lem_domain.npy", mmap_mode="r")
cap = tm + 1.4 * np.maximum(tp - tm, 150.0)
capr = tm + 1.4 * (tp - tm)
pin = reg & (np.asarray(z) >= cap - 5.0)
pinr = reg & (np.asarray(z) >= capr - 5.0)
print("pinned (widened cap) px", int(pin.sum()), "share", round(float(pin.sum() / reg.sum()), 4), "; ruled cap", int(pinr.sum()))
# lone proximity
P = json.loads((RF / fg / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
part = P["inputs"]["partition"]
cls = np.load(RF / part / f"{slug}_partition.npz")["cls"]
ii = np.cumsum(np.cumsum(np.pad(reg, ((1, 0), (1, 0))).astype(np.int64), 0), 1)
pp = np.cumsum(np.cumsum(np.pad(pin, ((1, 0), (1, 0))).astype(np.int64), 0), 1)
dd = np.cumsum(np.cumsum(np.pad(np.asarray(dom), ((1, 0), (1, 0))).astype(np.int64), 0), 1)
ll = np.cumsum(np.cumsum(np.pad(cls == 5, ((1, 0), (1, 0))).astype(np.int64), 0), 1)
H, W = reg.shape


def box(c, y, x):
    return int(c[y + S, x + S] - c[y, x + S] - c[y + S, x] + c[y, x])


best = []
for y in range(max(0, ys.min() - S // 2), min(H - S, ys.max()), 25):
    for x in range(max(0, xs.min() - S // 2), min(W - S, xs.max()), 25):
        r = box(ii, y, x) / S / S
        if r < 0.5:
            continue
        d = box(dd, y, x) / S / S
        if d > 0.985:
            continue
        best.append((box(pp, y, x), r, d, box(ll, y, x), y, x))
best.sort(reverse=True)
for b in best[:15]:
    print(dict(pinned=b[0], region_share=round(b[1], 3), dom_share=round(b[2], 3), lone_px=b[3], y=b[4], x=b[5]))
