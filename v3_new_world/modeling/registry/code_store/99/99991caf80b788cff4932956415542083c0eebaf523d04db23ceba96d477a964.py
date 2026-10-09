"""Exploration (agent C, scratch): recompute the ET provinces, check them against the ledger, and describe what Stage C
v15 (rf1/uplift_field_20260926_v4_ela_tarem) did on the bound provinces."""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402

OUT = Path(__file__).resolve().parent
RF = RP.RF
slug = "ela_tarem"
t0 = time.perf_counter()
P = RP.recompute(slug)
print("recompute s", round(time.perf_counter() - t0, 1), "labels", P["n_labels"], "max_rel_err", P["max_rel_err"], "same_method", P["same_method"])
np.savez_compressed(OUT / "et_provinces_recomputed.npz", lab=P["lab"], core=P["core"])
json.dump(dict(check=P["check"], max_rel_err=P["max_rel_err"], partition=P["partition"], ledger=P["ledger"], method=P["method"]),
          open(OUT / "et_province_check.json", "w"), indent=1)
F = np.load(RF / "uplift_field_20260926_v4_ela_tarem" / f"{slug}_uplift_field.npz")
upl_type = F["upl_type"]; upl_group = F["upl_group"]; upl_mean = F["upl_mean"]; upl_peak = F["upl_peak"]
Pp = np.load(RF / P["partition"] / f"{slug}_partition.npz"); cls = Pp["cls"]
z_rec = np.load(RF / P["partition"] / f"{slug}_elev_feathered.npy")
lab = P["lab"]
REG = {"ET-1": [2, 33, 37, 1], "ET-2": [22, 16, 43, 86, 48, 11, 32, 106], "ET-3": [26, 10, 15, 17, 4, 12, 9, 34, 46, 14, 29, 11, 18, 36]}
lone = cls == 5; hill = cls == 6
lab_l, n_l = ndimage.label(lone, np.ones((3, 3), bool))
ltop = ndimage.maximum(z_rec, lab_l, np.arange(n_l + 1))
for r, ids in REG.items():
    for i in ids:
        p = P["patches"][f"ET-RC{i:02d}"]
        m = lab == p["label"]
        ut = upl_type[m]
        lids = np.unique(lab_l[m & lone]); lids = lids[lids > 0]
        print(r, p["patch"], "px", int(m.sum()), "types", {int(k): int(v) for k, v in zip(*np.unique(ut, return_counts=True))},
              "groups", sorted(set(np.unique(upl_group[m & (upl_type == 2)]).tolist()))[:6],
              "B p50", round(float(np.median(z_rec[m & (cls == 12)])) if (m & (cls == 12)).any() else -1),
              "hill top p50/max", (round(float(np.median(z_rec[m & hill]))), round(float(z_rec[m & hill].max()))) if (m & hill).any() else None,
              "lone tops", sorted([int(ltop[j]) for j in lids])[-5:],
              "v15 mean/peak p50 (type2)", (round(float(np.median(upl_mean[m & (upl_type == 2)]))), round(float(np.median(upl_peak[m & (upl_type == 2)])))) if (m & (upl_type == 2)).any() else None)
