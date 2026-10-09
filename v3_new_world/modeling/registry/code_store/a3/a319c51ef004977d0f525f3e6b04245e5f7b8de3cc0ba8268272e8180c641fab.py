"""Scratch (agent_I): the graded-with-room seams still extreme after l3_seam_grade_v2 -- profiles along the normal.
usage: python diag_resid.py <slug> <lem folder name> <run dir> <class code> [n samples] [unit]"""
import sys
from pathlib import Path
import numpy as np
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
slug, lem, run, c = sys.argv[1], sys.argv[2], Path(sys.argv[3]), int(sys.argv[4])
n = int(sys.argv[5]) if len(sys.argv) > 5 else 12
unit = int(sys.argv[6]) if len(sys.argv) > 6 else None
zi = np.load(PROJ / "intermediates/rf1" / lem / f"{slug}_lem.npy", mmap_mode="r")
zo = np.load(run / f"{slug}_seam_graded.npy", mmap_mode="r")
T = np.load(run / f"{slug}_seam_cells.npz")
import json
r = json.loads((run / "seam_grade_report.json").read_text(encoding="utf-8"))
dy, dx = r["cell_km"]
H, W = zi.shape
noroom = T["graded"] & (np.nan_to_num(T["w_asked_km"]) * 1.35 > T["room_km"])
sel = T["interior"] & T["extreme_after"] & T["graded"] & ~noroom & (T["cls"] == c)
if unit is not None:
    sel &= T["unit"] == unit
idx = np.nonzero(sel)[0]
print("cells", idx.size, "units", np.unique(T["unit"][idx], return_counts=True))
rng = np.random.default_rng(1)
for i in rng.choice(idx, min(n, idx.size), replace=False):
    y, x, ny, nx = T["ys"][i], T["xs"][i], T["ny"][i], T["nx"][i]
    s = np.arange(-30, 41, 5.0)
    py = np.clip(np.rint(y + s * ny / dy), 0, H - 1).astype(int); px = np.clip(np.rint(x + s * nx / dx), 0, W - 1).astype(int)
    print(f"[{y},{x}] unit {T['unit'][i]} drop {T['drop_m'][i]:.0f} w asked/used {T['w_asked_km'][i]:.1f}/{T['w_used_km'][i]:.1f} room {T['room_km'][i]:.0f} ratio {T['ratio_before'][i]:.2f}->{T['ratio_after'][i]:.2f}")
    print("   s  ", " ".join(f"{v:6.0f}" for v in s))
    print("   in ", " ".join(f"{v:6.0f}" for v in zi[py, px]))
    print("   out", " ".join(f"{v:6.0f}" for v in zo[py, px]))
