"""Acquire the planned anchor tiles with the existing paced/recoverable fetcher."""
from pathlib import Path
import json,subprocess,sys
root=Path(__file__).resolve().parents[4];b=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
plan=b/'uruguay_capacity_plan_20261110/out';cfg=json.loads((plan/'PLAN.json').read_text());campaign=b/'uruguay_capacity_acquisition_20261110';work=campaign/'work';work.mkdir()
with (work/'acquisition.log').open('x') as log:
 result=subprocess.run([sys.executable,'-B',str(root/'v3_new_world/modeling/scripts/c1_etopo_windows_v8.py'),'--raw-gis-catalog',str(plan/'tiles.catalog.json'),'--out',str(campaign/'out'),'--recover-raw-archive',cfg['recovery_archive'],'--recover-sha256',cfg['recovery_sha256'],'--raw-pause-seconds','0.25','--budget-seconds','1440'],stdout=log,stderr=log)
raise SystemExit(result.returncode)
