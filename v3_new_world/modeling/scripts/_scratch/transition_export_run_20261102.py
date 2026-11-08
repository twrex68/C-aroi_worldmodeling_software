"""Reuse existing terrain and GIS environments sequentially, no installs."""
import os,sys,subprocess
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';work=ev/'_w_transition_gis_20261102_r2';work.mkdir()
with (work/'check.log').open('x',buffering=1) as log:
 subprocess.run([sys.executable,'-B','_scratch/transition_export_geometry_20261102.py'],check=True,stdout=log,stderr=log)
 subprocess.run([str(root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'),'-B','_scratch/transition_export_20261102_v2.py'],check=True,stdout=log,stderr=log)