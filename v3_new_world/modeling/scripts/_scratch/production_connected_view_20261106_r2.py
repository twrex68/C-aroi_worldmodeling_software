"""Reuse inspector57 and registered scientific imagery; no terrain shaping."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
work=ev/'_w_pcv_20261106_r2';out=ev/'production_connected_view_20261106_r2'
work.mkdir();out.mkdir()
with (work/'render.log').open('w') as log:
 subprocess.run([sys.executable,'-B',str(s/'_s12_patchers/make_earth_source_inspection_v58.py')],stdout=log,stderr=subprocess.STDOUT,check=True)
 subprocess.run([str(root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'),'-B',str(s/'_scratch/earth_source_inspection_20261031_v58.py'),'--connected-proposal',str(ev/'production_connected_adaptation_20261106_r3'),'--check',str(ev/'production_connected_readback_20261106/READBACK.json'),'--references',str(ev/'source_variety_readback_20261105_r2'),'--eligibility',str(ev/'source_eligibility_20261031'),'--control',str(ev/'production_single_support_20261103'),'--out',str(out/'visual')],stdout=log,stderr=subprocess.STDOUT,check=True)
