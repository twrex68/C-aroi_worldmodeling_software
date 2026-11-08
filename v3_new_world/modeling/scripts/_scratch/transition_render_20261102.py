"""Render existing saved/recovered transition; no sampling or terrain solve."""
import os,sys,subprocess
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';work=ev/'_w_transition_review_20261102';work.mkdir()
with (work/'check.log').open('x',buffering=1) as log:
 subprocess.run([sys.executable,'-B','_s12_patchers/make_transition_dispatch_20261102.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v26','--distinct-context-review',str(ev/'transition_readback_20261102'),'--context',str(ev/'transition_context_20261102'),'--source',str(ev/'fine_nested_source_20261101'),'--transition-support',str(ev/'transition_support_20261102'),'--out',str(ev/'transition_review_20261102')],check=True,stdout=log,stderr=log)