"""Existing inspector/renderer line, receiving-aware guidance annotations."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
work=ev/'_w_prav_20261107';out=ev/'production_receiving_arrangement_view_20261107'
work.mkdir();out.mkdir()
with (work/'render.log').open('x') as log:
 subprocess.run([sys.executable,'-B',str(s/'_s12_patchers/make_earth_source_inspection_v61.py')],stdout=log,stderr=subprocess.STDOUT,check=True)
 subprocess.run([str(root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'),'-B',str(s/'_scratch/earth_source_inspection_20261031_v61.py'),'--connected-proposal',str(ev/'production_receiving_arrangement_20261107'),'--check',str(ev/'production_receiving_arrangement_readback_20261107/READBACK.json'),'--references',str(ev/'source_variety_readback_20261105_r2'),'--eligibility',str(ev/'source_eligibility_20261031'),'--control',str(ev/'production_single_support_20261103'),'--out',str(out/'visual')],stdout=log,stderr=subprocess.STDOUT,check=True)
