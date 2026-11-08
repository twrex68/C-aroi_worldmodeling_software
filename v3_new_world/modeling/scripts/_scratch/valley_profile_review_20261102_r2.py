"""Preserved correction of source-profile legend; existing inspector only."""
import os,sys,subprocess
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
work=ev/'_w_vpr2';work.mkdir()
with (work/'render.log').open('x') as log:
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v34.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v34','--valley-profiles',str(ev/'holistic_profile_scale_check_20261102'),'--source-bank',str(ev/'source_extent_proposal_20261101_r2'),'--out',str(ev/'valley_profile_review_20261102_r2')],check=True,stdout=log,stderr=log)
