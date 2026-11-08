"""Existing inspector, one scope-only decision sheet; no terrain generation.
REUSE CHECK: inspector36 extends35 and reads the exact retained scope masks.
"""
import os,json,subprocess,sys,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'holistic_catchment_scope_review_20261102';work=ev/'_w_hcsr_20261102';out.mkdir();work.mkdir()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=json.loads((ev/'repair25_approved_cycle_20261101.json').read_text(encoding='utf-8-sig'));assert ledger['layout_baseline']+ledger['new_layouts']<ledger['layout_cap']
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v36.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v36','--fine-catchment-scope',str(ev/'holistic_fine_catchment_audit_20261102'),'--seed',str(ev/'holistic_seed_20261102'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
