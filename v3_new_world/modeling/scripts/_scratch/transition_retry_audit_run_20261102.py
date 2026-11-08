"""Batch existing independent readback and read-only bound attribution."""
import subprocess,sys,os
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);work=root/'ChatGPT/world_model/evidence/LP_R04_20261025/_w_transition_retry_audit_20261102'
subprocess.run([sys.executable,'-B','-m','_scratch.transition_retry_audit_20261102'],check=True)
with (work/'bounds.log').open('x',buffering=1) as log:
 subprocess.run([sys.executable,'-B','-m','_scratch.transition_bound_diagnosis_20261102'],check=True,stdout=log,stderr=log)
