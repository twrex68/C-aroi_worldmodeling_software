"""Existing inspector51 renders proposed dry-valley tests; no terrain fitting."""
from pathlib import Path
import subprocess,sys,os
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_view_20261106';work=ev/'_w_sgv_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
with (work/'view.log').open('x') as log:subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v51','--gap-cases',str(ev/'source_gap_cases_20261106'),'--imagery',str(ev/'source_gap_imagery_20261106_r3'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
