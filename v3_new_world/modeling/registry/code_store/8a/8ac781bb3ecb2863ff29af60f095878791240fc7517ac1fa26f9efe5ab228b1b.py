"""agent C: R100-5 check on the window runs -- every lone stamp inside the window (not cut by its edge): its final summit,
the p90 of the final surface on a 3-px ring around it, and the prominence (summit - ring p90), for each run.

    python lone_prominence.py <out.json> <label:lem dir> ...
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
AC = Path(__file__).resolve().parent
y0, x0, h, w = 2700, 2950, 500, 650
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
cls = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")["cls"][sw]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
lab, n = ndimage.label(cls == 5, np.ones((3, 3), bool))
objs = ndimage.find_objects(lab)
rep = {}
for arg in sys.argv[2:]:
    name, d = arg.split(":", 1)
    z = np.load(AC / d / "ela_tarem_lem.npy").astype(np.float64)
    rows = []
    for i, sl in enumerate(objs, 1):
        if sl is None or sl[0].start < 4 or sl[1].start < 4 or sl[0].stop > h - 4 or sl[1].stop > w - 4:
            continue
        s2 = (slice(sl[0].start - 4, sl[0].stop + 4), slice(sl[1].start - 4, sl[1].stop + 4))
        m = lab[s2] == i
        ring = ndimage.binary_dilation(m, np.ones((3, 3), bool), 3) & ~m & (cls[s2] != 5)
        if not ring.any():
            continue
        top = float(z[s2][m].max()); rp = float(np.percentile(z[s2][ring], 90))
        rows.append(dict(lone=i, px=int(m.sum()), record_summit=round(float(zr[s2][m].max()), 1), final_summit=round(top, 1), ring_p90=round(rp, 1), prominence=round(top - rp, 1)))
    pr = np.array([r["prominence"] for r in rows])
    rep[name] = dict(lones=len(rows), below_ring_p90=int((pr < 0).sum()), prominence_lt_50m=int((pr < 50).sum()),
                     prominence_m_min_p10_p50=[round(float(pr.min()), 1), round(float(np.percentile(pr, 10)), 1), round(float(np.median(pr)), 1)],
                     lowest5=sorted(rows, key=lambda r: r["prominence"])[:5])
    print(name, {k: v for k, v in rep[name].items() if k != "lowest5"}, rep[name]["lowest5"][:3])
Path(sys.argv[1]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
