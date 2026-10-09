"""agent_H2 (find_ma.py generalised: python find_win.py H W SLUG FIELDGEN): overview (read-only): the sheet, the range components (cls 4), the largest, and candidate windows
H x W (N-S x E-W cells) with the highest range share inside it.  python find_ma.py [H W]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug = sys.argv[3]
F = np.load(RF / sys.argv[4] / f"{slug}_uplift_field.npz")
table = json.loads((RF / sys.argv[4] / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
part = table["inputs"]["partition"]
P = np.load(RF / part / f"{slug}_partition.npz")
cls = P["cls"]
Hs, Ws = cls.shape
print("sheet", cls.shape, "partition", part, "field keys", F.files[:40])
vals, cnt = np.unique(cls, return_counts=True)
print("cls counts", dict(zip(vals.tolist(), cnt.tolist())))
rng = cls == 4
lab, n = ndimage.label(rng, np.ones((3, 3), bool))
sz = np.bincount(lab.ravel()); sz[0] = 0
o = np.argsort(sz)[::-1][:8]
objs = ndimage.find_objects(lab)
for i in o:
    sl = objs[i - 1]
    print("range comp", int(i), "px", int(sz[i]), "bbox y", sl[0].start, sl[0].stop, "x", sl[1].start, sl[1].stop)
dom = np.isin(cls, (4, 5, 6, 11))
H = int(sys.argv[1]) if len(sys.argv) > 1 else 400
W = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
big = lab == o[0]
ii = np.cumsum(np.cumsum(np.pad(big, ((1, 0), (1, 0))).astype(np.int64), 0), 1)
dd = np.cumsum(np.cumsum(np.pad(dom, ((1, 0), (1, 0))).astype(np.int64), 0), 1)
rr = np.cumsum(np.cumsum(np.pad(rng, ((1, 0), (1, 0))).astype(np.int64), 0), 1)
ww = np.cumsum(np.cumsum(np.pad(np.isin(cls, (0, 1, 2)), ((1, 0), (1, 0))).astype(np.int64), 0), 1)
upl = F["upl_type"]
uu = np.cumsum(np.cumsum(np.pad(upl > 0, ((1, 0), (1, 0))).astype(np.int64), 0), 1)


def box(c, y, x):
    return int(c[y + H, x + W] - c[y, x + W] - c[y + H, x] + c[y, x])


sl = objs[o[0] - 1]
best = []
for y in range(max(0, sl[0].start - H // 2), min(Hs - H, sl[0].stop), 20):
    for x in range(max(0, sl[1].start - W // 2), min(Ws - W, sl[1].stop), 20):
        best.append((box(ii, y, x), box(rr, y, x), box(dd, y, x), box(ww, y, x), box(uu, y, x), y, x))
best.sort(reverse=True)
for b in best[:12]:
    print(dict(bigrange_share=round(b[0] / H / W, 3), range_share=round(b[1] / H / W, 3), dom_share=round(b[2] / H / W, 3),
               water_share=round(b[3] / H / W, 3), upland_share=round(b[4] / H / W, 3), y=b[5], x=b[6]))
