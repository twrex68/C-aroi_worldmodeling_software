"""Existing inspector lineage; review saved current terrain, never shape it."""
import os,sys,json,subprocess,contextlib
from pathlib import Path
r=Path(os.environ['CEAROI_PROJECT']);e=r/'ChatGPT/world_model/evidence/LP_R04_20261025';out=e/'holistic_fine_morphology_view_20261103_r6';work=e/'_w_hfmv_20261103_r6';out.mkdir();work.mkdir()
l=json.loads((e/'repair25_approved_cycle_20261101.json').read_text(encoding='utf-8-sig'));assert l['layout_baseline']+l['new_layouts']<l['layout_cap']
with (work/'check.log').open('x',buffering=1) as f,contextlib.redirect_stdout(f),contextlib.redirect_stderr(f):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v38.py'],check=True,stdout=f,stderr=f)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v38','--fine-grade',str(e),'--out',str(out/'visual')],check=True,stdout=f,stderr=f)
