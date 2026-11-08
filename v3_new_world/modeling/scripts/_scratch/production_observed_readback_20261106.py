"""Independent saved guidance readback before any Cëaroi height solve.
Reuse production_placement_readback's sample/registration checks. Observed
contexts may contain NaNs; only fully observed final-owner stencils contribute.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time
from collections import Counter
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'production_observed_landscape_20261106_recovery2';out=ev/'production_observed_readback_20261106';work=ev/'_w_porb_20261106';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import cearoi_s12_sheet_geom_v3 as G
 started=time.perf_counter();report=read(src/'READBACK.json');inputs=read(src/'INPUTS.json')
 assert report['inputs_sha256']==sha(src/'INPUTS.json') and report['payload_sha256']==sha(src/'guidance.npz')
 ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106'];support=plan['fitting_support_review'];assert sha(support['surface'])==inputs['support_sha256']
 with np.load(support['surface']) as f:free=f['adaptation_allowed'];fixed=f['authored_fixed']
 control=ev/'production_single_support_20261103/read_support.npz';assert sha(control)==inputs['control_sha256']
 with np.load(control) as f:base=f['baseline_m'];assert f['valid'].all() and not f['authored_protected'].any() and not f['water'].any()
 with np.load(src/'guidance.npz') as f:
  owner=f['context_owner'];core=f['core_owner'];texture=f['source_texture_m'];east=f['east_difference_m'];south=f['south_difference_m']
 assert np.array_equal(owner>0,free) and np.array_equal(owner[core>0],core[core>0]);assert np.isfinite(texture).all() and np.isfinite(east).all() and np.isfinite(south).all()
 assert not owner[fixed].any() and not core[fixed].any()
 expected_e=np.diff(base.astype(float),axis=1);expected_s=np.diff(base.astype(float),axis=0)
 h,w=base.shape;g=G.sheet_geom('lp',frame=inputs['frame']);lat,_=g.latlon(np.arange(h),np.zeros(h));dy,dx=g.nt.step_km(lat);dy=float(np.max(np.asarray(dy)))*1000;dx=np.broadcast_to(dx,lat.shape)*1000
 assert max(float(dx.max()),dy)<=25. and base.size<=64000000
 assert sha(plan['source_observation_review']['source_readback'])==inputs['source_readback_sha256']
 banks={}
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
 for row in read(plan['source_observation_review']['source_readback'])['references']:
  e=row['source'];ident=row['id']
  for k in ('grid','binding','routing'):assert sha(e[k])==e[k+'_sha256']
  with np.load(e['binding']) as f:eligible=f['eligible']
  with np.load(e['routing']) as f:labels=f['labels']
  observed=eligible&~water.get(ident+'_mapped_water',np.zeros(eligible.shape,bool))
  banks[ident]=dict(labels=labels,safe=ndimage.binary_erosion(observed,np.ones((5,5),bool)),uses=np.zeros(labels.shape,np.uint32),owned=0)
 entries=[json.loads(line) for line in (src/'samples.jsonl').read_text().splitlines()];assert len(entries)==len(report['placements'])
 assert [p['unit_id'] for p in report['placements']]==list(range(1,len(entries)+1));assert owner.max()<=len(entries)
 rotations=[np.array(r) for r in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))];identities=Counter();texture_error=0.;cores=0
 for entry,p in zip(entries,report['placements']):
  path=(src/entry['path']).resolve();assert path.is_relative_to(ev.resolve()) and sha(path)==entry['sha256']
  with np.load(path) as f:sample=f['sampled_m'];record=json.loads(str(f['record_json']))
  assert record==entry['record'] and all(record[k]==v for k,v in p.items())
  uid=p['unit_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];take=owner[sl]==uid;m=core[sl]==uid
  assert sample.dtype==np.float64 and sample.shape==(y1-y0+2,x1-x0+2) and int(m.sum())==p['core_cells']
  if p['complete_core']:
   assert ndimage.label(m,np.ones((3,3),bool))[1]==1;identities[(p['reference_id'],p['source_label'])]+=1;cores+=int(m.sum())
  else:assert not m.any()
  if not take.any():continue
  centre=sample[1:-1,1:-1];right=sample[1:-1,2:];left=sample[1:-1,:-2];down=sample[2:,1:-1];up=sample[:-2,1:-1]
  assert all(np.isfinite(a[take]).all() for a in (centre,right,left,down,up))
  texture_error=max(texture_error,float(np.max(abs(texture[sl][take]-(centre-p['source_mean_m'])[take]))))
  for target,contribution,mask in ((expected_e[y0:y1,x0:x1],right-centre,take&free[y0:y1,x0+1:x1+1]),(expected_e[y0:y1,x0-1:x1-1],centre-left,take&free[y0:y1,x0-1:x1-1]),(expected_s[y0:y1,x0:x1],down-centre,take&free[y0+1:y1+1,x0:x1]),(expected_s[y0-1:y1-1,x0:x1],centre-up,take&free[y0-1:y1-1,x0:x1])):
   target[mask]+=.5*contribution[mask]
  # Final ownership only: overwritten preparation samples do not count as
  # retained source use. Count each source centre once per placement, avoiding
  # the false repetition caused by multiple target cells sampling one centre.
  yy,xx=np.nonzero(take);cy,cx=p['centre_yx'];a,b,c,d=p['source_window_yxyx'];xy=np.column_stack(((xx+x0-cx)*dx[yy+y0],-(yy+y0-cy)*dy))
  mapped=xy@rotations[p['quarter_turn']].T+np.array([(d-c-1)*12.5,-(b-a-1)*12.5]);sy=np.rint(-mapped[:,1]/25.).astype(int)+a;sx=np.rint(mapped[:,0]/25.).astype(int)+c
  bank=banks[p['reference_id']];assert bank['safe'][sy,sx].all();bank['owned']+=int(take.sum());indices=np.unique(sy*bank['uses'].shape[1]+sx);bank['uses'].ravel()[indices]+=1
  if uid%250==0:print('saved placements checked',uid,flush=True)
 assert texture_error==0. and cores==int((core>0).sum())
 gradient_error=0.;scale=1.
 for actual,expected in ((east,expected_e),(south,expected_s)):
  for a in range(0,actual.shape[0],64):
   gradient_error=max(gradient_error,float(np.max(abs(actual[a:a+64]-expected[a:a+64]))));scale=max(scale,float(np.max(abs(actual[a:a+64]))))
 bound=64*np.finfo(float).eps*scale;assert gradient_error<=bound
 assert sum(b['owned'] for b in banks.values())==int(free.sum())
 accepted=ledger['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 output=dict(status='FULL_SAVED_OBSERVED_GUIDANCE_READBACK_PASS_NOT_TERRAIN',source_report_sha256=sha(src/'READBACK.json'),guidance_sha256=report['payload_sha256'],samples_checked=len(entries),frame_cells=base.size,allowed_cells=int(free.sum()),source_texture_max_error_m=texture_error,gradient_max_roundoff_error_m=gradient_error,roundoff_bound_m=bound,connected_complete_core_cells=cores,distinct_complete_source_units=len(identities),repeated_complete_source_units=sum(v>1 for v in identities.values()),maximum_unit_uses=max(identities.values()),final_source_use=[dict(reference_id=k,owned_target_cells=b['owned'],used_source_centres=int((b['uses']>0).sum()),multiply_used_source_centres=int((b['uses']>1).sum()),maximum_placement_use=int(b['uses'].max())) for k,b in banks.items()],control_and_accepted_pilot_unchanged=True,physical_anchor_has_no_source_overwrite=True,elapsed_seconds=time.perf_counter()-started,terrain_attempts=0,layouts=0,limitations=['No scalar terrain or hydrological acceptance.','Input reuse counts are not a regional structural novelty score.','Actual receiving banks, constrained-fit capacity, source/target morphology and visual review remain required.'])
 with (out/'READBACK.json').open('x') as f:json.dump(output,f,indent=2);f.flush();os.fsync(f.fileno())
