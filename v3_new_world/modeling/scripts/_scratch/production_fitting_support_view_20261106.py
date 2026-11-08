"""Independently inspect saved fitting masks, render through inspector55.
Reuse existing bounded owner, geography and art registration; no terrain.
"""
from pathlib import Path
import os,sys,subprocess,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_fitting_support_view_20261106';work=ev/'_w_pfsv_20261106';work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v55.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v55','--production-fitting-support',str(ev/'production_fitting_support_20261106'),'--native-inventory',str(ev/'production_geography_review_20261103'),'--flat-art',str(root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png'),'--out',str(out)],check=True,stdout=log,stderr=log)
