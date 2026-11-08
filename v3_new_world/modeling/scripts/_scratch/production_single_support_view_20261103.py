"""Render new source/control geometry in the existing inspector45 line.
Reuse source26 saved support and inspector44 native-art conventions. No
new terrain, source selection, solver or accepted-data modification.
"""
from pathlib import Path
import os,sys,json,subprocess,traceback,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_single_support_view_20261103';work=ev/'_w_psupportview_20261103';work.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v45.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v45',
  '--single-grid-support',str(ev/'production_single_support_20261103'),
  '--native-inventory',str(ev/'production_geography_review_20261103'),
  '--flat-art',str(root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png'),
  '--out',str(out)],check=True,stdout=log,stderr=log)
 print((out/'READBACK.json').read_text(),flush=True)
