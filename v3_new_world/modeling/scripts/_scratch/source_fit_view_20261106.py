"""Use inspector49 for the measured fitted-reach diagnosis; no data alteration."""
from pathlib import Path
import subprocess,sys,os
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_fit_view_20261106';work=ev/'_w_sfv_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
cmd=[sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v49','--recomposed25',str(ev/'source_recomposition_fit_readback_20261106'),'--fit-analysis',str(ev/'source_recomposition_fit_20261106'),'--composition',str(ev/'source_context_repair_20261106'),'--references',str(ev/'source_variety_readback_20261105_r2'),'--eligibility',str(ev/'source_eligibility_20261031'),'--out',str(out/'visual')]
with (work/'view.log').open('x') as f:subprocess.run(cmd,stdout=f,stderr=f,check=True)
