"""Run approved frozen transition profile through existing chain56/tracker4."""
import os,sys,subprocess
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);work=root/'v3_new_world/modeling/intermediates/rf1/_w_lp_rolling_gis_25m_20261102_transition2';work.mkdir()
profile=root/'ChatGPT/world_model/evidence/LP_R04_20261025/transition_retry_profile_20261102/profile.json'
with (work/'check.log').open('x',buffering=1) as log:
 subprocess.run([sys.executable,'-B','c1_s12_medium_chain_v56.py','--fine-review',str(profile)],check=True,stdout=log,stderr=log)
