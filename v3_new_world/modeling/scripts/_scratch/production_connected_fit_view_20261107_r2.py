"""Reuse inspector59/renderer2; matched actual-grid GIS and fitted terrain."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
work=ev/'_w_pcfv_20261107_r2';out=ev/'production_connected_fit_view_20261107_r2';work.mkdir();out.mkdir()
with (work/'render.log').open('x') as log:
 subprocess.run([sys.executable,'-B',str(s/'_s12_patchers/make_earth_source_inspection_v60.py')],stdout=log,stderr=subprocess.STDOUT,check=True)
 subprocess.run([str(root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'),'-B',str(s/'_scratch/earth_source_inspection_20261031_v60.py'),'--fitted-connected',str(ev/'production_connected_adaptation_20261106_r3'),'--check',str(ev/'production_connected_readback_20261106/READBACK.json'),'--references',str(ev/'source_variety_readback_20261105_r2'),'--eligibility',str(ev/'source_eligibility_20261031'),'--control',str(ev/'production_single_support_20261103'),'--fit',str(ev/'production_connected_fit_20261107'),'--sampling',str(ev/'production_connected_sampling_20261107'),'--readback',str(ev/'production_connected_fit_readback_20261107'),'--out',str(out/'visual')],stdout=log,stderr=subprocess.STDOUT,check=True)
