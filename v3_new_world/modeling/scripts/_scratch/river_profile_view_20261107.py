"""Reuse inspector61/62 and the existing GIS rendering environment."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'river_profile_view_20261107';work=ev/'_w_rpv_20261107';out.mkdir();work.mkdir()
with (work/'render.log').open('x') as log:
 subprocess.run([sys.executable,'-B',str(s/'_s12_patchers/make_earth_source_inspection_v62.py')],check=True,stdout=log,stderr=log)
 subprocess.run([str(root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'),'-B',str(s/'_scratch/earth_source_inspection_20261031_v62.py'),'--profile-qualification',str(ev/'river_profile_qualification_20261107'),'--diagnosis',str(ev/'river_profile_diagnosis_20261107'),'--references',str(ev/'source_variety_readback_20261105_r2'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
