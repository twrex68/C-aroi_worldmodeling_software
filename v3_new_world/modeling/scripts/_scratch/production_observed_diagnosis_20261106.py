"""Read-only diagnosis of stopped actual-Cearoi source placement.
REUSE CHECK: production_observed_readback saved-sample checks and the earlier
production_placement_readback source-coordinate comparison. No terrain solve,
new Earth reconstruction, alternative router or modified reference field.
"""
from pathlib import Path
import json,hashlib,os,sys,contextlib,traceback
from collections import defaultdict
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'production_observed_landscape_20261106_recovery2';out=ev/'production_observed_diagnosis_20261106';work=ev/'_w_pod_20261106';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def failure(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=failure
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import cearoi_s12_sheet_geom_v3 as G
 result=read(root/'ChatGPT/world_model/evidence/production_observed_landscape_20261106_recovery2_owner.result.json');assert result['accounting']['active_processes']==0
 inputs=read(src/'INPUTS.json');entries=[json.loads(line) for line in (src/'samples.jsonl').read_text().splitlines()];groups=defaultdict(list);banks={};rows=[]
 for entry in entries:
  path=(src/entry['path']).resolve();assert path.is_relative_to(ev.resolve()) and sha(path)==entry['sha256']
  with np.load(path) as f:assert json.loads(str(f['record_json']))==entry['record']
  p=entry['record']
  if p['complete_core']:groups[(p['reference_id'],p['source_label'],p['quarter_turn'])].append(entry)
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
 for row in read(ev/'production_source_observations_20261106/READBACK.json')['references']:
  ident=row['id'];entry=row['source']
  for k in ('grid','binding','routing'):assert sha(entry[k])==entry[k+'_sha256']
  with np.load(entry['binding']) as f:eligible=f['eligible']
  with np.load(entry['routing']) as f:labels=f['labels']
  observed=eligible&~water.get(ident+'_mapped_water',np.zeros(eligible.shape,bool));safe=ndimage.binary_erosion(observed,np.ones((5,5),bool));pool=row['viable_context_pool']
  core=np.isin(labels,[p['label'] for p in pool]);context=np.zeros(labels.shape,bool)
  for p in pool:
   a,b,c,d=p['bbox_yxyx'];context[a:b,c:d]=True
  banks[ident]=labels
  rows.append(dict(id=ident,approved_km2=float(eligible.sum()*.000625),observed_km2=float(observed.sum()*.000625),safe_observed_km2=float(safe.sum()*.000625),pool_count=len(pool),pool_core_km2=float(core.sum()*.000625),pool_context_observed_km2=float((context&safe).sum()*.000625),safe_observed_outside_pool_context_km2=float((safe&~context).sum()*.000625),largest_core_km2=max(p['branch_area_km2'] for p in pool)))
 g=G.sheet_geom('lp',frame=inputs['frame']);h=8357;lat,_=g.latlon(np.arange(h),np.zeros(h));dy,dx=g.nt.step_km(lat);dy=float(np.max(np.asarray(dy)))*1000;dx=np.broadcast_to(dx,lat.shape)*1000
 turns=[np.array(r) for r in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))];pairs=[]
 def source_coordinates(entry,sy,sx):
  p=entry['record'];a,b,c,d=p['source_window_yxyx'];cy,cx=p['centre_yx'];y0,y1,x0,x1=p['bbox_yxyx']
  xy=np.column_stack(((sx-c)*25.-(d-c-1)*12.5,-(sy-a)*25.+(b-a-1)*12.5))@turns[p['quarter_turn']]
  ty=cy-xy[:,1]/dy;tx=cx+xy[:,0]/np.interp(ty,np.arange(h),dx)
  with np.load(src/entry['path']) as f:sample=f['sampled_m']
  return ndimage.map_coordinates(sample,np.array((ty-y0+1,tx-x0+1)),order=1,prefilter=False,mode='constant',cval=np.nan)
 for ident,labels in banks.items():
  options=[v for k,v in groups.items() if k[0]==ident and len(v)>1]
  if not options:pairs.append(dict(id=ident,repeated_same_orientation=False));continue
  group=max(options,key=lambda v:v[0]['record']['core_cells']);group=sorted(group,key=lambda e:e['record']['centre_yx'][0]);i=min(range(len(group)-1),key=lambda i:group[i+1]['record']['centre_yx'][0]-group[i]['record']['centre_yx'][0]);p,q=group[i:i+2]
  sy,sx=np.nonzero(labels==p['record']['source_label']);aa=source_coordinates(p,sy,sx);bb=source_coordinates(q,sy,sx);good=np.isfinite(aa)&np.isfinite(bb);assert good.sum()>3
  design=np.column_stack((np.ones(good.sum()),sx[good]-sx[good].mean(),sy[good]-sy[good].mean()));aa=aa[good];bb=bb[good];aa-=design@np.linalg.lstsq(design,aa,rcond=None)[0];bb-=design@np.linalg.lstsq(design,bb,rcond=None)[0]
  pairs.append(dict(id=ident,units=[p['unit_id'],q['unit_id']],source_label=p['record']['source_label'],core_samples=int(good.sum()),plane_removed_guidance_correlation=float(np.corrcoef(aa,bb)[0,1]),guidance_difference_rms_m=float(np.sqrt(np.mean((aa-bb)**2))),source_relief_rms_m=float(np.std(aa))))
 ledger=read(ev/'repair25_approved_cycle_20261101.json');accepted=ledger['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 report=dict(status='REPETITION_AND_RESTRICTED_SOURCE_CAPACITY_DIAGNOSED_NOT_TERRAIN',entries_checked=len(entries),journal_sha256=sha(src/'samples.jsonl'),unique_source_units=len({k[:2] for k in groups}),distinct_same_orientation_groups=len(groups),repeated_same_orientation_groups=sum(len(v)>1 for v in groups.values()),maximum_same_orientation_uses=max(map(len,groups.values())),banks=rows,source_guidance_pairs=pairs,accepted_pilot_unchanged=True,terrain_attempts=0,layouts=0,limitations=['Guidance comparison is not a completed terrain comparison.','Different core identities may still share surrounding source terrain.','The full approved bank remains available; the strict dry-tree pool is an implementation restriction.','A gradient fit is not evidence of structural novelty; no changed terrain has been generated.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
