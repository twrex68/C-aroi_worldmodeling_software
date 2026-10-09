"""agent_F: the v19 proof (ii). A = a field with the regions and NO contract; B = the same with the contract. On every cell
that is a bound-region cell in A (upl_type 2, upl_group >= 40000), every array of B must equal A's; per region counts; the
region cells B adds (island cells the regions take once v17's island loop no longer holds them); where B changes cells.

    python region_proof.py --slug sironia --part <partition dir> --a <no-contract field> --b <contract field> --json out.json
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

G0 = 40000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True); ap.add_argument("--part", required=True)
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True); ap.add_argument("--json", required=True)
    a = ap.parse_args()
    A = np.load(Path(a.a) / f"{a.slug}_uplift_field.npz"); B = np.load(Path(a.b) / f"{a.slug}_uplift_field.npz")
    tA = A["upl_type"]; gA = A["upl_group"]; tB = B["upl_type"]; gB = B["upl_group"]
    regA = (tA == 2) & (gA >= G0); regB = (tB == 2) & (gB >= G0)
    out = dict(a=a.a, b=a.b, region_cells_a=int(regA.sum()), region_cells_b=int(regB.sum()),
               region_cells_a_not_b=int((regA & ~regB).sum()), region_cells_b_not_a=int((regB & ~regA).sum()), per_key={}, per_region={})
    diff_any = np.zeros(regA.shape, bool)
    changed = np.zeros(regA.shape, bool)
    for k in A.files:
        x, y = A[k], B[k]
        if np.issubdtype(x.dtype, np.floating):
            d = ~((x == y) | (np.isnan(x) & np.isnan(y)))
        else:
            d = x != y
        changed |= d
        out["per_key"][k] = dict(diff_on_region_cells_a=int((d & regA).sum()), diff_all=int(d.sum()))
        diff_any |= d & regA
    out["region_cells_a_bit_exact"] = int((regA & ~diff_any).sum())
    out["region_cells_a_any_diff"] = int(diff_any.sum())
    ridA = A["region_id"] if "region_id" in A.files else None
    for g in np.unique(gA[regA]):
        mA = regA & (gA == g); mB = regB & (gB == g)
        out["per_region"][int(g - G0)] = dict(cells_a=int(mA.sum()), cells_b=int(mB.sum()), bit_exact_a_cells=int((mA & ~diff_any).sum()),
                                              added_in_b=int((mB & ~mA).sum()))
    P = np.load(Path(a.part) / f"{a.slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lab, n = ndimage.label(land, np.ones((3, 3), bool))
    px = np.bincount(lab.ravel(), minlength=n + 1); px[0] = 0
    main = int(np.argmax(px))
    isl = (lab > 0) & (lab != main)
    out["changed_cells"] = int(changed.sum())
    out["changed_on_islands"] = int((changed & isl).sum())
    out["changed_on_mainland_or_water"] = int((changed & ~isl).sum())
    if (changed & ~isl).any():
        oc = changed & ~isl
        out["off_island_changes_by_cls"] = {int(c): int(v) for c, v in zip(*np.unique(cls[oc], return_counts=True))}
        out["off_island_changes_by_key"] = {k: int(((~((A[k] == B[k]) | (np.isnan(A[k]) & np.isnan(B[k]))) if np.issubdtype(A[k].dtype, np.floating) else (A[k] != B[k])) & oc).sum()) for k in A.files}
    out["island_cells"] = int(isl.sum())
    out["island_region_cells_a"] = int((isl & regA).sum()); out["island_region_cells_b"] = int((isl & regB).sum())
    out["island_contract_cells_b"] = int((isl & (tB == 3) & (gB >= 25000) & (gB < 30000)).sum())
    out["island_type_b"] = {int(t): int(v) for t, v in zip(*np.unique(tB[isl], return_counts=True))}
    out["island_type_a"] = {int(t): int(v) for t, v in zip(*np.unique(tA[isl], return_counts=True))}
    Path(a.json).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "per_key"}, indent=1))
    print("per key (diff on A's region cells / all):", {k: (v["diff_on_region_cells_a"], v["diff_all"]) for k, v in out["per_key"].items()})


if __name__ == "__main__":
    main()
