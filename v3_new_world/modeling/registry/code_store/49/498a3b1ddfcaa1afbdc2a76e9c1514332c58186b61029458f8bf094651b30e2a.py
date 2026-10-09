"""agent_F: (1) bit-exact check of a v18 field against a reference field (every array); (2) with --contract, the cells a
flag-ON field changes against the flag-OFF field, located against the contract bodies (the inventory's labelling).

    python compare_fields.py --slug ela_tarem --a <ref dir> --b <new dir> [--contract <on dir>] [--json out.json]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
PART = {"ela_tarem": "partition_20260925_v17e_ela_tarem", "lp": "partition_20260924_v17d_lp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--contract", action="store_true", help="b is a flag-ON field: locate its changes")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    A = np.load(Path(a.a) / f"{a.slug}_uplift_field.npz"); B = np.load(Path(a.b) / f"{a.slug}_uplift_field.npz")
    out = dict(a=str(a.a), b=str(a.b), keys_a=len(A.files), keys_b=len(B.files), missing=[k for k in A.files if k not in B.files],
               extra=[k for k in B.files if k not in A.files], per_key={})
    changed = None
    for k in A.files:
        if k not in B.files:
            continue
        x, y = A[k], B[k]
        same_shape = x.shape == y.shape and x.dtype == y.dtype
        eq = bool(same_shape and np.array_equal(x, y, equal_nan=bool(np.issubdtype(x.dtype, np.floating))))
        rec = dict(equal=eq, dtype=str(x.dtype), shape=list(x.shape))
        if not eq and same_shape:
            if np.issubdtype(x.dtype, np.floating):
                d = ~((x == y) | (np.isnan(x) & np.isnan(y)))
            else:
                d = x != y
            rec["n_diff"] = int(d.sum())
            changed = d if changed is None else (changed | d)
        out["per_key"][k] = rec
    out["all_equal"] = all(r["equal"] for r in out["per_key"].values()) and not out["missing"]
    if a.contract and changed is not None:
        P = np.load(RF / PART[a.slug] / f"{a.slug}_partition.npz")
        cls, lake_id = P["cls"], P["lake_id"]
        tab = json.loads((Path(a.b) / f"{a.slug}_uplift_table.json").read_text(encoding="utf-8"))
        ic = tab["uplands_v9"]["island_contract_v18"]
        bodies = [r["body"] for r in ic["list"]]
        land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
        lab, _ = ndimage.label(land, np.ones((3, 3), bool))
        inb = np.isin(lab, bodies)
        ut_b = B["upl_type"]; pc_b = B["pass_col"]
        out["changed_cells"] = int(changed.sum())
        out["changed_in_contract_bodies"] = int((changed & inb).sum())
        out["changed_outside"] = int((changed & ~inb).sum())
        if (changed & ~inb).any():
            oc = changed & ~inb
            out["outside_by_cls"] = {int(c): int(n) for c, n in zip(*np.unique(cls[oc], return_counts=True))}
            out["outside_pass_col"] = int((oc & pc_b).sum())
            ys, xs = np.nonzero(oc)
            out["outside_bbox"] = [int(ys.min()), int(xs.min()), int(ys.max()), int(xs.max())]
        out["contract_body_px"] = int(inb.sum())
        out["contract_cells_type3"] = int((inb & (ut_b == 3)).sum())
    print(json.dumps({k: v for k, v in out.items() if k != "per_key"}, indent=1))
    print("per key:", {k: (v["equal"] if v["equal"] else v.get("n_diff", "shape/dtype")) for k, v in out["per_key"].items()})
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
