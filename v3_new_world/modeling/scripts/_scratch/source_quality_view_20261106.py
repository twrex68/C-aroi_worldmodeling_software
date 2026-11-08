"""Render exact water-quality proposal through existing inspector50; no adoption."""
from pathlib import Path
import os,subprocess,sys
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_quality_view_20261106';work=ev/'_w_sqv_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
cmd=[sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v50','--source-water',str(ev/'source_water_inventory_20261106'),'--references',str(ev/'source_variety_readback_20261105_r2'),'--composition',str(ev/'source_context_repair_20261106'),'--imagery',str(ev/'source_reach_imagery_20261106'),'--out',str(out/'visual')]
with (work/'view.log').open('x') as f:subprocess.run(cmd,stdout=f,stderr=f,check=True)
