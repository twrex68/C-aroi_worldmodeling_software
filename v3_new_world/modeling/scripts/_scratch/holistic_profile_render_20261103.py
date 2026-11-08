"""One saved-field layout in the existing inspector line; no terrain rerun."""
import os,sys,subprocess,contextlib,json
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'holistic_profile_review_20261103';work=ev/'_w_hpv_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
with (work/'render.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=json.loads((ev/'repair25_approved_cycle_20261101.json').read_text(encoding='utf-8-sig'));assert ledger['layout_baseline']+ledger['new_layouts']<ledger['layout_cap']
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v40.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','_scratch/earth_source_inspection_20261031_v40.py','--profile-repair',str(ev/'holistic_profile_readback_20261103_r6'),'--process-surface',str(root/'v3_new_world/modeling/intermediates/rf1/hp25_20261103_r2/step_001.npz'),'--reference-surface',str(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz'),'--geometry-record',str(ev/'holistic_alignment_20261102/READBACK.json'),'--slug','lp','--prior-repair',str(ev/'holistic_physical_integrity_support_20261103'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
