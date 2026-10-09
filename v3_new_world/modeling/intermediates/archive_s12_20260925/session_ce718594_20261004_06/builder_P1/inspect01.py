import numpy as np, json, sys
RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"

field_dir = RF + r"\uplift_field_20261003_m1_ela_tarem"
F = np.load(field_dir + r"\ela_tarem_uplift_field.npz")
print("FIELD keys:", F.files)
for k in F.files:
    a = F[k]
    print(f"  {k}: shape={a.shape} dtype={a.dtype} min={np.nanmin(a) if a.size else None} max={np.nanmax(a) if a.size else None}")

print()
tbl = json.load(open(field_dir + r"\ela_tarem_uplift_table.json", encoding="utf-8"))
print("TABLE top-level keys:", list(tbl.keys()))
print(json.dumps(tbl.get("inputs", {}), indent=1)[:2000])

fj_dir = RF + r"\fjord_regions_20261003_m1_ela_tarem"
import os
print()
print("FJORD REGIONS dir:", os.listdir(fj_dir))
FJ = np.load(fj_dir + r"\ela_tarem_fjord_regions.npz")
print("FJ keys:", FJ.files)
for k in FJ.files:
    a = FJ[k]
    print(f"  {k}: shape={a.shape} dtype={a.dtype}")

part_dir = RF + r"\partition_20260925_v17e_ela_tarem"
P = np.load(part_dir + r"\ela_tarem_partition.npz")
print()
print("PARTITION keys:", P.files)
for k in P.files:
    a = P[k]
    print(f"  {k}: shape={a.shape} dtype={a.dtype}")
