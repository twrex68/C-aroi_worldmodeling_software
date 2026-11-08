"""Resume saved placement readback, then use existing inspector line; no solve."""
import os,sys,subprocess
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
subprocess.run([sys.executable,'-B','_scratch/transition_readback_20261102.py'],check=True)
with (ev/'_w_transition_readback_20261102/check.log').open('a',buffering=1) as log:
 subprocess.run([sys.executable,'-B','_s12_patchers/make_transition_inspection_20261102.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v25','--distinct-context-review',str(ev/'transition_readback_20261102'),'--context',str(ev/'transition_context_20261102'),'--source',str(ev/'fine_nested_source_20261101'),'--transition-support',str(ev/'transition_support_20261102'),'--out',str(ev/'transition_readback_20261102/visual')],check=True,stdout=log,stderr=log)