"""Inventory actual supported donor hierarchy before changing selection.
REUSE CHECK: S19 maximal complete source trees, accepted area means/bindings,
F59 dense placement and saved solve. No source or terrain mutation.
"""
import os,json,time,hashlib
from pathlib import Path
import numpy as np
import l3_source_support_v19 as S
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'group_inventory_20261101';out.mkdir();start=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sr=read(ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json');cfg=read(ev/'all_rows_profile_20261101/profile.json')
rows=[]
with np.load(sr['source_path']) as saved:
 for ref in sr['references']:
  z=saved[ref['source_key']];v=np.ones(z.shape,bool);m={k:np.full(z.shape,x,np.float32) for k,x in dict(gyy=.075,gxy=0,gyx=0,gxx=.075).items()};cases=[]
  for collar in (5,1):
   eligible=np.zeros(z.shape,bool);eligible[collar:-collar,collar:-collar]=True
   lab,graph,rec=S.complete_source_features(z,v,eligible,m,np.full(z.shape,.075**2),.09)
   sizes=np.array([f['cells'] for f in rec['features']]);cases.append(dict(collar=collar,units=len(sizes),total_cells=int(sizes.sum()),cell_percentiles=np.percentile(sizes,[0,50,90,100]).tolist(),raw_pits=rec['raw_eligible_pits'],largest=sorted(rec['features'],key=lambda f:-f['cells'])[:3]))
  rows.append(dict(id=ref['id'],cases=cases))
with np.load(cfg['witness']) as d:edges=d['edges'];drops=d['drops']
with np.load(Path(cfg['output'])/'terrain_75m.npz') as d:z=d['height_m'];free=d['editable']
with np.load(Path(cfg['assembly']).parents[1]/'placement/placement.npz') as d:owner=d['node_owner'].ravel()
same=(owner[edges[:,0]]>0)&(owner[edges[:,0]]==owner[edges[:,1]])
slack=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]]-drops
groups={name:dict(count=int(mask.sum()),near_binding=int(np.sum(slack[mask]<1e-5)),drop_percentiles_m=np.percentile(slack[mask]+drops[mask],[0,50,90,99,100]).tolist()) for name,mask in [('within_complete_source_unit',same),('context_or_cut',~same)]}
result=dict(status='SUPPORTED_GROUP_INVENTORY_NOT_ADMISSION',sources=rows,actual_constraint_groups=groups,seconds=time.perf_counter()-start,terrain_attempts=0,interpretation='One-cell collar is a read-support inventory only, not expanded art-direction approval or a new adopted bank. Existing extraction already returns maximal complete raw trees; do not claim hidden larger trees at the same eligibility.')
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
