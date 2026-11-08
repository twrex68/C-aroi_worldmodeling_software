"""Saved production source comparisons through inspector56/shared renderer.
Reuse registered imagery; no network, new reference footprint or terrain fit.
"""
from pathlib import Path
import os,sys,subprocess,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_source_observations_view_20261106';work=ev/'_w_psov_20261106';work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v56.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v56','--production-observations',str(ev/'production_source_observations_20261106'),'--catalog',str(ev/'source_variety_readback_20261105_r2/READBACK.json'),'--eligibility',str(ev/'source_eligibility_20261031/INSPECTION.json'),'--out',str(out)],check=True,stdout=log,stderr=log)
