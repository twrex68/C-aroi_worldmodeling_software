"""First bounded known-ground reconstruction, using the existing gradient fit.
REUSE CHECK: F108 join_earth_gradients and F43 contact-profile mismatch. One
leave-one-reference-out method across six reviewed cases; no target truth in
selection or fitting, no new physical erosion or separate terrain generator.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,argparse
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_reconstruction_20261106_r2';work=ev/'_w_sgr_20261106_r2'
ap=argparse.ArgumentParser();ap.add_argument('--case');args=ap.parse_args()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
 with p.open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
if args.case is None:
 out.mkdir();work.mkdir();ledger=read(ev/'repair25_approved_cycle_20261101.json');approval=ledger['production_receiving_plan']['variety_repair']['gap_reconstruction_qualification']['selection_review'];assert approval['approved'];cases=read(approval['cases']);assert sha(approval['cases'])==approval['cases_sha256']
 for case in cases['references']:
  with (work/(case['id']+'.log')).open('x') as log:subprocess.run([sys.executable,'-B','-m','_scratch.source_gap_reconstruction_20261106_r2','--case',case['id']],check=True,stdout=log,stderr=log)
 reports=[read(out/(c['id']+'_READBACK.json')) for c in cases['references']]
 save(out/'READBACK.json',dict(status='SOURCE_GAP_CANDIDATE_REQUIRES_INDEPENDENT_FIDELITY_AND_DRAINAGE',references=reports,selection_approval=approval,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['This is a six-reference method benchmark, not Cëaroi terrain or final novelty.','Each case excludes its own hidden truth; remaining references supply candidate guidance.','Held measured context is a validation condition, not a new production constraint.','No assumption that a water-covered Earth bed was recovered.']))
else:
 os.environ['NUMBA_CACHE_DIR']=str(work/('n_'+args.case))
 import numpy as np
 from scipy import ndimage
 import l3_plains_stage_v108 as F
 cases=read(ev/'source_gap_screen_20261106/READBACK.json')['references'];case=next(c for c in cases if c['id']==args.case);assert sha(case['observations'])==case['observations_sha256']
 # Target truth and raw source arrays are never opened in this process.
 # A fresh process per target prevents a previous donor array remaining in
 # scope when that reference becomes the withheld target.
 forbidden={Path(case['truth']).resolve(),Path(case['source_grid']).resolve()};original_load=np.load;opened=[]
 def load(path,*a,**kw):
  p=Path(path).resolve();assert p not in forbidden,'Target truth access';opened.append(str(p));return original_load(path,*a,**kw)
 with load(case['observations']) as f:observed=f['observed'];values=f['height_m']
 assert np.isnan(values[~observed]).all() and np.isfinite(values[observed]).all();unknown=~observed;perimeter=ndimage.binary_dilation(unknown,structure=np.ones((3,3),bool))&observed;assert perimeter.any();ranked=[];choices=[]
 # Height-only matching at one arbitrary source position can place a donor
 # ridge across the recipient valley. Use the existing contact-gradient rule
 # and integer registration inside the SAME reviewed source windows instead.
 # No derivative or search score uses hidden target ground.
 base=np.where(observed,values,0.);target_e=np.diff(base,axis=1);target_s=np.diff(base,axis=0)
 contact_e=observed[:,:-1]&observed[:,1:]&(perimeter[:,:-1]|perimeter[:,1:]);contact_s=observed[:-1]&observed[1:]&(perimeter[:-1]|perimeter[1:]);assert contact_e.any() and contact_s.any()
 required=ndimage.binary_dilation(unknown,structure=np.ones((3,3),bool),iterations=2)
 ry,rx=np.nonzero(required);ey,ex=np.nonzero(contact_e);sy,sx=np.nonzero(contact_s);h,w=values.shape
 for donor in cases:
  if donor['id']==case['id']:continue
  assert sha(donor['truth'])==donor['truth_sha256']
  with load(donor['truth']) as f:z=f['height_m'];valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
  for quarter in (0,2):
   native=np.rot90(z,quarter).copy();native_valid=np.rot90(valid,quarter).copy();assert native.shape==values.shape
   east0=np.diff(native,axis=1);south0=np.diff(native,axis=0);best=None;tested=0
   for dy in range(-int(ry.min()),h-int(ry.max())):
    for dx in range(-int(rx.min()),w-int(rx.max())):
     if not native_valid[ry+dy,rx+dx].all():continue
     de=target_e[ey,ex]-east0[ey+dy,ex+dx];ds=target_s[sy,sx]-south0[sy+dy,sx+dx];cost=float((np.dot(de,de)+np.dot(ds,ds))/(len(de)+len(ds)));tested+=1
     key=(cost,abs(dy)+abs(dx),dy,dx)
     if best is None or key<best:best=key
   if best is None:
    ranked.append(dict(reference_id=donor['id'],quarter_turn=quarter,eligible=False,reason='No fully observed registered support inside reviewed window'));continue
   cost,_,dy,dx=best;source=np.zeros(values.shape);source[ry,rx]=native[ry+dy,rx+dx];delta=values[perimeter]-source[perimeter]
   record=dict(reference_id=donor['id'],quarter_turn=quarter,source_shift_yx=[dy,dx],eligible=True,datum_offset_m=float(delta.mean()),boundary_height_mse_m2=float(np.var(delta)),contact_gradient_mse_m2=cost,registration_positions_tested=tested,source_payload_sha256=donor['truth_sha256']);ranked.append(record);choices.append((cost,donor['id'],quarter,source,record))
 if not choices:raise ValueError('No fully observed other-reference gradient support')
 _,_,_,source,choice=min(choices,key=lambda c:c[:3]);base=np.where(observed,values,0.);east=np.diff(source,axis=1);south=np.diff(source,axis=0);known_e=observed[:,:-1]&observed[:,1:];known_s=observed[:-1]&observed[1:];target_e=np.diff(base,axis=1);target_s=np.diff(base,axis=0);east[known_e]=target_e[known_e];south[known_s]=target_s[known_s]
 kwargs=dict(rtol=1e-11,atol=1e-9,maxiter=2000)
 height,fit=F.join_earth_gradients(base,np.ones(base.shape,bool),observed,east,south,np.ones(east.shape),np.ones(south.shape),**kwargs)
 # Verify numerical initialization does not become a zero-height or flatness
 # prior. The equations must produce the same terrain from a shifted start.
 shifted=base.copy();shifted[unknown]=100.;check,_=F.join_earth_gradients(shifted,np.ones(base.shape,bool),observed,east,south,np.ones(east.shape),np.ones(south.shape),**kwargs)
 init_error=float(np.max(abs(check-height)));assert init_error<1e-6 and np.array_equal(height[observed],values[observed]) and np.isfinite(height).all()
 payload=out/(case['id']+'_candidate.npz')
 with payload.open('xb') as f:np.savez_compressed(f,height_m=height,observed=observed,east_difference_m=east,south_difference_m=south);f.flush();os.fsync(f.fileno())
 report=dict(id=case['id'],status='MODELLED_GAP_NOT_OBSERVED_EARTH_TERRAIN',payload=str(payload),payload_sha256=sha(payload),observations_sha256=case['observations_sha256'],held_observed_cells_exact=True,unknown_cells=int(unknown.sum()),selected_guidance=choice,candidate_guidance=ranked,selection='Minimum observed cardinal contact-gradient residual; integer translation and0/180degree rotation within same reviewed donor window; no scale/amplitude change, no target truth or fitted-output search.',fit=fit,initialization_invariance_max_m=init_error,target_truth_opened=False,opened_numeric_inputs=opened,producer_sha256=sha(F.__file__),physical_steps=0,terrain_attempts=0,layouts=0)
 save(out/(case['id']+'_READBACK.json'),report);print(json.dumps(report),flush=True)
