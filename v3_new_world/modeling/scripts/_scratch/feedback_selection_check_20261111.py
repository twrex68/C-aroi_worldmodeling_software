"""Compare shot-ID exclusion with an independent Python integer set oracle."""
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'feedback_selection_check_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np
from pyproj import Transformer
prior=json.loads((B/'gedi_pairing_plan_20261111/out/PLAN.json').read_text(encoding='utf-8-sig'));old=set(i for w in prior['windows'] for i in w['shot_numbers'])
with np.load(B/'gedi_expansion_intake_20261111/out/screened_shots.npz') as f:d={k:f[k] for k in f.files}
ids=d['shot_number'];mixed=np.isin(ids,list(old));exact=np.fromiter((int(v) in old for v in ids),dtype=bool,count=len(ids));typed=np.isin(ids,np.array(list(old),dtype=np.uint64))
x,y=Transformer.from_crs(4326,32753,always_xy=True).transform(d['lon_lowestmode'],d['lat_lowestmode']);gx=np.floor(x/10000).astype(int);gy=np.floor(y/10000).astype(int);cells=set(zip(gx,gy));h=d['orbit']%5==0
r=dict(dtype=str(ids.dtype),list_dtype=str(np.array(list(old)).dtype),prior_ids=len(old),mixed_matches=int(mixed.sum()),exact_matches=int(exact.sum()),typed_matches=int(typed.sum()),mismatches=int((mixed!=exact).sum()),typed_matches_oracle=bool(np.array_equal(typed,exact)),all_cells=len(cells),exact_excluded_cells=len(set(zip(gx[exact],gy[exact]))),mixed_excluded_cells=len(set(zip(gx[mixed],gy[mixed]))),reserved_cells=len(set(zip(gx[h],gy[h]))))
(O/'REPORT.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(r)
