"""Independent saved-array and manifest-preservation checks, no producer import."""
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import argparse, hashlib, json, sys, traceback
import numpy as np
import rasterio
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True); O=ap.parse_args().out; O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
checked={}
def bound(r):
 p=R/r['path']
 if r['path'] not in checked:checked[r['path']]=digest(p)
 assert checked[r['path']]==r['sha256'],r['path']
 return p
P=B/'bi12r2/out'; report=read(P/'REPORT.json')
for r in report.values():
 if isinstance(r,dict) and 'path' in r:bound(r)
bank=read(P/'BANK_REPORT.json'); approval=read(bound(bank['approval']))
assert approval['author_verbatim']=='Approved, continue.'
assert not any(approval[k] for k in ('full_bank_qualification','terrain_execution','new_resources'))
for p in approval['plates']:
 bound(p)
 for r in p['inputs']:bound(r)
for k in ('producer','verification'):bound(approval[k])
review=read(bound(approval['producer'])); historical=read(B/'a1_selection_confirmation_20261112/out/APPROVAL.json')
old=read(R/'ChatGPT/world_model/profiles/lp_production_manifest_v3.json'); new=read(P/'lp_production_manifest_v4.json')
allowed={'reference_banks','local_assets','derived_from','reference_inventory_revision'}
assert {k:v for k,v in old.items() if k not in allowed}=={k:v for k,v in new.items() if k not in allowed}
assert new['derived_from']['sha256']==digest(R/new['derived_from']['path'])
assert new['reference_inventory_revision']['bank_evidence']==report['bank_report']
assert new['reference_inventory_revision']['authority']==report['approval']
assert len(bank['sources'])==8
rows=[]; providers=defaultdict(Decimal); total=Decimal(0); continents=set(); n=0
for source in bank['sources']:
 count=core_count=0; masks=[]
 for frame in source['frames']:
  for key in ('source','mask','roles','imagery'):
   if key in frame:bound(frame[key])
  with np.load(bound(frame['mask'])) as a:
   m=a[frame['mask_key']].astype(bool)
   core=m&(a[frame['role_key']]==1) if 'roles' in frame else m
  count+=sum(np.count_nonzero(m[y:y+64]) for y in range(0,m.shape[0],64))
  core_count+=sum(np.count_nonzero(core[y:y+64]) for y in range(0,m.shape[0],64))
  p=bound(frame['source'])
  if p.suffix=='.npz':
   with np.load(p) as a:z=a[frame['height_key']]
  else:
   with rasterio.open(p) as ds:z=ds.read(1); assert np.all(ds.read_masks(1)[m]>0)
  assert z.shape==m.shape and np.isfinite(z[m]).all()
  masks.append((m,frame['transform']))
 # Independent integer-grid scatter, rather than coordinate sorting, checks
 # the original Kansas footprint against the approved expansion frame.
 if source['id']=='kansas_west':
  assert len(masks)==2
  (a,ta),(b,tb)=masks
  dx=(ta[2]-tb[2])/25; dy=(tb[5]-ta[5])/25
  assert dx==round(dx) and dy==round(dy)
  yy,xx=np.nonzero(a); xx+=int(dx); yy+=int(dy)
  inside=(xx>=0)&(xx<b.shape[1])&(yy>=0)&(yy<b.shape[0])
  assert not np.any(b[yy[inside],xx[inside]])
 area=Decimal(int(count))/1600
 assert area==Decimal(str(source['area_km2']))
 assert Decimal(int(core_count))/1600==Decimal(str(source['core_area_km2']))
 example=next(x for x in new['reference_banks'][0]['examples'] if x['id']==source['id'])
 s=example['representative_sample']
 assert s['frames']==source['frames'] and s['area_km2']==source['area_km2']
 assert s['qualification_status']!='qualified'
 if source['author_review_status']=='confirmed':
  original=next(x for x in review['spanish']+[review['southland']] if x['id']==source['id'])
  assert source['frames'][0]['mask']==original['package']
  assert s['author_review_evidence']==[report['approval']]
 else:
  oldframes=[x for x in historical['registered_frames'] if x['source_id']==source['id']]
  assert len(oldframes)==len(source['frames'])
  for a,b in zip(oldframes,source['frames']):
   assert a['mask_sha256']==b['mask']['sha256'] and a['grid_sha256']==b['source']['sha256']
 if 1000<=area<=5000:total+=area; providers[source['provider']]+=area; continents.add(source['continent']);n+=1
 rows.append(dict(id=source['id'],count=int(count),core_count=int(core_count),area_km2=float(area)))
assert n==7 and total==Decimal('11096.3325') and len(continents)==3
assert {k:float(v) for k,v in providers.items()}==bank['size_screen']['provider_area_km2']
assert bank['regional_sensitivity']['examples']==6
assert Decimal(str(bank['regional_sensitivity']['area_km2']))==total-Decimal('1096.08625')
assert bank['complete_qualified_banks']==0 and not new['production_authorized']
assert all(x['status']=='open' for x in new['gates'])
result=dict(passed=True,producer_report_sha256=digest(P/'REPORT.json'),checked_hashes=len(checked),sources=rows,
 size_screen_examples=n,size_screen_area_km2=float(total),continents=sorted(continents),
 kansas_mask_nonoverlap=True,historical_runner_stages_and_gates_unchanged=True,
 source_masks_and_approved_roles_unchanged=True,new_qualified_examples=0,
 limitation='Verifies saved custody and numerical size progress, not scientific qualification or regional independence.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
