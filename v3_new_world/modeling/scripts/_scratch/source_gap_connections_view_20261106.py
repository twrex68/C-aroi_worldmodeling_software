"""Independent visible-data check and existing-line connection guidance sheet."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_connections_view_20261106';work=ev/'_w_sgcv_20261106';out.mkdir();work.mkdir()
with (work/'patch.log').open('x') as log:subprocess.run([sys.executable,'-B','-m','_s12_patchers.make_earth_source_inspection_v54'],check=True,stdout=log,stderr=log)
with (work/'view.log').open('x') as log:subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v54','--gap-connections',str(ev/'source_gap_connections_20261106'),'--cases',str(ev/'source_gap_screen_20261106'),'--imagery',str(ev/'source_gap_screen_20261106/IMAGERY.json'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
