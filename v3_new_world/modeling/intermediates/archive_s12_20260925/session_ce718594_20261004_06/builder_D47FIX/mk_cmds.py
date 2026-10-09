import json
from pathlib import Path

WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47FIX")
RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"

STAGEC_COMMON = [
    "--slug", "alturasia",
    "--part", RF + r"\partition_20260924_v17d_alturasia",
    "--ruled", RF + r"\range_types_ruled_20260925_v4",
    "--atlas", RF + r"\range_atlas_20260924_v1",
    "--lone-uplands", "--island-uplands", "--release-upland-passes",
    "--lc-sigma-km", "45", "--lc-k", "3.0",
    "--regions", RF + r"\rough_region_bindings_20260926_v2\rough_region_bindings_all_v2.json",
    "--region-env-sigma-km", "60",
    "--island-contract", RF + r"\island_inventory_20260926_v2\inventory.json",
    "--island-contract-lake-islands", "--island-contract-keep-fjord",
    "--island-contract-plain-share", "0.225", "--island-contract-region-taper",
]

jobs = {
    "cmd_stageC_v23_baseline": ["python", str(WS / "l3_uplift_field_v23_src.py")] + STAGEC_COMMON + ["--out", str(WS / "outC_v23_baseline")],
    "cmd_stageC_v24_flagoff": ["python", str(WS / "l3_uplift_field_v24.py")] + STAGEC_COMMON + ["--out", str(WS / "outC_v24_flagoff")],
    "cmd_stageC_v24_flagon": ["python", str(WS / "l3_uplift_field_v24.py")] + STAGEC_COMMON + ["--stamp-base-rise", "radius=10;smooth=5;margin=100", "--out", str(WS / "outC_v24_flagon")],
}
for name, cmd in jobs.items():
    (WS / f"{name}.json").write_text(json.dumps(cmd), encoding="utf-8")
    print("wrote", name)
