"""agent_E scratch: v25's province blend of ET-3 against Stage C's own kind-fraction blend (c1_rough_regions_v2.membership).
With raised plateau (0.75, 25) and raised ridge and hill (0.55, 35), q0 is a linear map of Stage C's mean fraction fm
(0.35 plateau, 0.25 ridge): q0 = 0.55 + 2 (fm - 0.25). The two blends must agree to float precision on the region cells."""
import json
from pathlib import Path

import numpy as np

import c1_rough_provinces_v1 as RP
import c1_rough_regions_v2 as RR

HERE = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
d = np.load(HERE / "test_et3_blend.npz")
q0, RC, ug = d["q0"], d["RC"], d["ug"]
y0, x0 = 3164, 2950
H, W = q0.shape
B = RR.load_bindings(RF / "rough_region_bindings_20260926_v2" / "rough_region_bindings_all_v2.json", "ela_tarem")
reg = [r for r in B["regions"] if r["id"] == "ET-3"][0]
PV = RP.recompute("ela_tarem")
P = np.load(RF / PV["partition"] / "ela_tarem_partition.npz")
cls, lake = P["cls"], P["lake_id"]
water = np.isin(cls, (0, 1, 2, 3)) | (lake > 0)
R = RR.membership("ela_tarem", PV, reg, water, lake > 0, B["kinds"])
by0, by1, bx0, bx1 = R["bbox"]
print("Stage C bbox", R["bbox"])
fm = np.full((H, W), np.nan)
a0, a1 = max(by0, y0), min(by1, y0 + H); b0, b1 = max(bx0, x0), min(bx1, x0 + W)
fm[a0 - y0:a1 - y0, b0 - x0:b1 - x0] = R["fm"][a0 - by0:a1 - by0, b0 - bx0:b1 - bx0]
m = RC & (ug == 40003) & np.isfinite(fm)
pred = 0.55 + 2.0 * (fm[m] - 0.25)
err = np.abs(q0[m].astype(np.float64) - pred)
print("cells", int(m.sum()), "max |q0 - (0.55 + 2 (fm - 0.25))|", float(err.max()), "fm unique-ish", np.unique(np.round(fm[m], 3))[:12], "...")
print("fm share strictly between the kinds:", float(((fm[m] > 0.2501) & (fm[m] < 0.3499)).mean()))
