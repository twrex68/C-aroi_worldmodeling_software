import hashlib
import json
from pathlib import Path

MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
RF = MOD / "intermediates" / "rf1"
SCRIPTS = MOD / "scripts"
HERE = Path(__file__).parent

paths = [
    SCRIPTS / "s13_windows_v1.json",
    SCRIPTS / "l3_mountain_lem_v41.py",
    SCRIPTS / "s12_medium_stage_args_v1.json",
    SCRIPTS / "cearoi_s12_sheet_geom_v3.py",
    SCRIPTS / "cearoi_s12_sheet_geom_v2.py",
    SCRIPTS / "cearoi_s12_sheet_geom_v1.py",
    SCRIPTS / "l3_glacial_v5.py",
    SCRIPTS / "l3_seam_grade_v6.py",
    SCRIPTS / "l3_drainage_integrity_v5.py",
    SCRIPTS / "cearoi_diag_render_v3.py",
    RF / "uplift_field_20261003_m1_ela_tarem" / "ela_tarem_uplift_field.npz",
    RF / "uplift_field_20261003_m1_ela_tarem" / "ela_tarem_uplift_table.json",
    RF / "uplift_field_20261003_m1_ela_tarem" / "PROVENANCE.json",
    RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz",
    RF / "rough_region_bindings_20260926_v2" / "rough_region_bindings_all_v2.json",
    RF / "mountain_lem_20261003_m1_ela_tarem" / "ela_tarem_lem.npy",
    RF / "mountain_lem_20261003_m1_ela_tarem" / "ela_tarem_lem_raw.npy",
    RF / "mountain_lem_20261003_m1_ela_tarem" / "ela_tarem_lem_start.npy",
    RF / "mountain_lem_20261003_m1_ela_tarem" / "PROVENANCE.json",
    RF / "fjord_regions_20261003_m1_ela_tarem" / "ela_tarem_fjord_regions.npz",
]

out = {}
for p in paths:
    if not p.exists():
        out[str(p)] = "MISSING"
        continue
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    out[str(p)] = h.hexdigest()
    print(p.name, h.hexdigest())

(HERE / "input_hashes.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("wrote input_hashes.json")
