"""Inspect corrected known-ground cases before any reconstruction."""
from pathlib import Path
import subprocess,sys,os
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_view_20261106_r2';work=ev/'_w_sgv_20261106_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
with (work/'view.log').open('x') as log:subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v52','--gap-cases',str(ev/'source_gap_screen_20261106'),'--imagery',str(ev/'source_gap_screen_20261106/IMAGERY.json'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
