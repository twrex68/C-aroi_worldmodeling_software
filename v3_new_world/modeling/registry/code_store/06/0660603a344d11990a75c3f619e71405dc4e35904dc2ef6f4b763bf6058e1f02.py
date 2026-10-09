"""Scratch (agent_I): the l3_seam_grade_v2 units / classes / frozen parts in a window. usage: units_at.py <slug> <field> <part> <lem> y0 y1 x0 x1 [step]"""
import sys, json
from pathlib import Path
import numpy as np
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import l3_seam_grade_v2 as SG
RF = PROJ / "intermediates/rf1"
slug, fld, part, lem = sys.argv[1:5]
y0, y1, x0, x1 = map(int, sys.argv[5:9])
stp = int(sys.argv[9]) if len(sys.argv) > 9 else 1
F = np.load(RF / fld / f"{slug}_uplift_field.npz")
P = np.load(RF / part / f"{slug}_partition.npz")
cls, lake = P["cls"], P["lake_id"]
H, W = cls.shape
sw = (slice(0, H), slice(0, W))
z_rec = np.asarray(np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r"), np.float32)
t = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
kinds = {int(r["index"]): r["kind"] for r in ((t["uplands_v9"].get("regions_v16") or {}).get("regions") or [])}
cc, U, ucls, usub, land, water = SG.build_units(cls, lake, F, sw, z_rec, kinds, lambda s: None)
sl = (slice(y0, y1, stp), slice(x0, x1, stp))
np.set_printoptions(linewidth=260)
print("cc"); print(cc[sl])
print("U"); print(U[sl])
print("unit classes", {int(u): SG.CLASS_NAME.get(int(ucls[u])) for u in np.unique(U[sl])})
print("frozen-class cells", int(np.isin(cc[sl], SG.FROZEN_CLASSES).sum()))
