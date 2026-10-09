"""Write the argv-list JSON command files for the v25 smoke tests, reusing the EXACT same Stage C inputs
(partition v17d, ranges ruled v4, atlas v1, rough-region bindings v2, island inventory v2, the same
island-contract/lone-upland/region flags) that builder_D47FIX used for the v23 baseline / v24 flag-off / v24
flag-on runs on the full Altruëasia sheet -- so the three npz outputs are directly comparable byte-for-byte.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"
RF1 = PROJECT + r"\v3_new_world\modeling\intermediates\rf1"

BASE_ARGS = [
    "--slug", "alturasia",
    "--part", RF1 + r"\partition_20260924_v17d_alturasia",
    "--ruled", RF1 + r"\range_types_ruled_20260925_v4",
    "--atlas", RF1 + r"\range_atlas_20260924_v1",
    "--lone-uplands", "--island-uplands", "--release-upland-passes",
    "--lc-sigma-km", "45", "--lc-k", "3.0",
    "--regions", RF1 + r"\rough_region_bindings_20260926_v2\rough_region_bindings_all_v2.json",
    "--region-env-sigma-km", "60",
    "--island-contract", RF1 + r"\island_inventory_20260926_v2\inventory.json",
    "--island-contract-lake-islands", "--island-contract-keep-fjord",
    "--island-contract-plain-share", "0.225", "--island-contract-region-taper",
]

v25_script = str(HERE / "l3_uplift_field_v25.py")

flagoff = ["python", v25_script] + BASE_ARGS + ["--out", str(HERE / "outC_v25_flagoff")]
flagon = ["python", v25_script] + BASE_ARGS + ["--stamp-base-rise", "radius=10;smooth=5;margin=100",
                                                "--out", str(HERE / "outC_v25_flagon")]

(HERE / "cmd_stageC_v25_flagoff.json").write_text(json.dumps(flagoff), encoding="utf-8")
(HERE / "cmd_stageC_v25_flagon.json").write_text(json.dumps(flagon), encoding="utf-8")
print("wrote cmd_stageC_v25_flagoff.json and cmd_stageC_v25_flagon.json")
