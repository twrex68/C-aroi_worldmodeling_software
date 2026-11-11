"""Inventory retained eight-area evidence before proposing masks.
REUSE CHECK: source_variety_readback and widened readbacks supply geometry,
identities and prior approvals. This reads them without resampling terrain.
"""
from pathlib import Path
import hashlib, json, os
import numpy as np
root=Path(__file__).resolve().parents[4]
b=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=b/'qualification_inventory_20261110/out';work=out.with_name('work')
out.mkdir();work.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
old=read(b/'source_variety_readback_20261105_r2/READBACK.json')['references']
refs=read(root/'ChatGPT/world_model/profiles/lp_production_manifest_v3.json')['reference_banks'][0]['examples']
rows=[]
for ref in refs:
 p=root/ref['assets'][0]['path'];digest=hashlib.sha256(p.read_bytes()).hexdigest();assert digest==ref['assets'][0]['sha256']
 row=dict(id=ref['id'],path=str(p),sha256=digest,arrays={})
 with np.load(p) as f:
  for k in f.files:
   a=f[k];s=dict(shape=list(a.shape),dtype=str(a.dtype))
   if a.dtype==bool:s.update(cells=int(a.sum()),area_km2=float(a.sum()*.025**2))
   elif np.issubdtype(a.dtype,np.number):s.update(finite=bool(np.isfinite(a).all()),min=float(a.min()),max=float(a.max()))
   row['arrays'][k]=s
 prior=next((v for v in old if v['id']==ref['id']),None)
 if prior:
  row['previous']={k:prior[k] for k in ['geometry','imagery','view_km','step_km','saved_grid','saved_grid_sha256'] if k in prior}
  row['previous']['source']={k:v for k,v in prior['source'].items() if k!='members'}
 rows.append(row)
masks=[]
for rel in ['source_variety_proposal_20261105/proposed_masks.npz','source_water_inventory_20261106/water_overlap.npz','source_eligibility_20261031/source_masks.npz']:
 p=b/rel
 if p.exists():
  item=dict(path=str(p),arrays={})
  with np.load(p) as f:
   for k in f.files:
    a=f[k]
    if a.dtype==bool:item['arrays'][k]=dict(shape=list(a.shape),cells=int(a.sum()))
  masks.append(item)
result=dict(references=rows,prior_masks=masks,terrain_attempts=0,layouts=0,physical_steps=0)
with (out/'INVENTORY.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print('Eight-source inventory saved',flush=True)
