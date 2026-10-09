"""agent_A2 scratch: print the heights / classes / domain around a point of a window run.
usage: python dump_local.py <run> <y> <x> <half>"""
import json
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
run, Y, X, h2 = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
r = json.loads((run / "report.json").read_text(encoding="utf-8"))
y0, x0, h, w = r["window"]
slug = r["slug"]
cls = np.load(RF / r["partition"] / f"{slug}_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
z = np.load(run / f"{slug}_lem.npy")
dom = np.load(run / f"{slug}_lem_domain.npy")
zs = np.load(run / f"{slug}_lem_start.npy")
yy, xx = Y - y0, X - x0
sl = (slice(yy - h2, yy + h2 + 1), slice(xx - h2, xx + h2 + 1))
print("cols", list(range(X - h2, X + h2 + 1)))
for nm, a, f in (("z", z, "{:6.0f}"), ("start", zs, "{:6.0f}"), ("cls/dom", None, None)):
    print("==", nm)
    for j in range(2 * h2 + 1):
        if a is not None:
            print(f"{Y - h2 + j:5d} " + " ".join(f.format(v) for v in a[sl][j]))
        else:
            print(f"{Y - h2 + j:5d} " + " ".join(f"{c:4d}{'d' if d else '.'} " for c, d in zip(cls[sl][j], dom[sl][j])))
