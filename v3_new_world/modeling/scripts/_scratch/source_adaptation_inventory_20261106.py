"""Approved bank binding, exact inclusion proof and whole-landform inventory.
REUSE CHECK: F103 default/physical sampler, F104 mask inclusion repair; S27's
existing complete_source_features and raw drainage; F43 composition evidence
and F69/F70 whole-context diagnosis. No terrain or deformation is generated.
Keep all 6-12 GIS references and actual before/after morphology obligations;
raw D8 completeness is not surveyed hydrology or complete natural bank proof.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,runpy,ast,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'source_adaptation_inventory_20261106';work=ev/'_w_sai_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_plains_stage_v103 as old
 runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v104.py'))
 import l3_plains_stage_v104 as F
 import l3_source_support_v27 as S
 started=time.monotonic()
 funcs=lambda p:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(p).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 a,b=funcs(old.__file__),funcs(F.__file__);assert all(a[k]==b[k] for k in a if k!='prepare_distinct_earth_target_neighbourhoods')
 cases=[]
 for h,w,kh,kw in ((8,13,2,3),(31,27,7,9),(21,21,11,11)):
  yy,xx=np.indices((h,w));e=((xx<.6*w)|(yy<.6*h))&~((yy==1)&(xx==2));expected=np.array([[e[y:y+kh,x:x+kw].all() for x in range(w-kw+1)] for y in range(h-kh+1)])
  assert np.array_equal(F._earth_eligible_source_windows(e,e.shape,(kh,kw)),expected);cases.append([h,w,kh,kw])
 h,w=250,1000;y=np.arange(h)[:,None];x=np.arange(w)[None,:];base=200.+.003*x-.002*y;free=np.zeros((h,w),bool);free[2:-2,2:-2]=True;centres=[[120,xx] for xx in (120,270,420,570,720,870)];banks=[]
 for i in range(6):
  sy,sx=np.indices((480,480));banks.append(dict(id='fixture_'+str(i),height_m=30*np.sin((sx+i*7)/37)+20*np.cos((sy+i*3)/53),step_m=25.,accepted_window_yx=[120,120]))
 args=(base,free,banks,np.full(h,24.9),25.,centres,'approved_mask_null_fixture')
 aa,qa=old.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True)
 bb,qb=F.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True)
 assert qa==qb and all(np.array_equal(aa[k],bb[k]) for k in aa);del aa,bb
 # Exercise the actual selector with excluded L-corner and complete primary
 # windows; a separate zero-height fixture is not used as scientific evidence.
 for bank in banks:
  e=np.ones((480,480),bool);e[360:,:120]=False;bank['eligible']=e
 cc,qc=F.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True)
 for r in qc['placements']:
  oy,ox=r['source_window_yx'];assert banks[r['bank_index']]['eligible'][oy:oy+240,ox:ox+240].all()
 del cc
 banks[0]['eligible'][120,120]=False
 try:F.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True)
 except ValueError as error:assert 'Accepted source core' in str(error)
 else:raise AssertionError('Excluded primary source context accepted')
 save('FIXTURES.json',dict(status='PASS',exact_direct_window_cases=cases,legacy_arrays_receipts_bit_exact=True,masked_actual_selection_checked=True,excluded_primary_rejected=True,unchanged_functions=len(a)-1,producer_sha256=sha(F.__file__)))
 print('fixtures complete',time.monotonic()-started,flush=True)
 ledger=read(ev/'repair25_approved_cycle_20261101.json');approval=ledger['production_receiving_plan']['variety_repair'];assert approval['source_footprints_approved']
 pp=ev/'source_variety_proposal_20261105';assert sha(pp/'proposed_masks.npz')==approval['approved_masks_sha256'];assert sha(pp/'proposal.png')==approval['approved_plate_sha256']
 sources=read(ev/'source_variety_readback_20261105_r2/READBACK.json')['references'];rows=[]
 with np.load(pp/'proposed_masks.npz') as masks:
  for ref in sources:
   ident=ref['id'];grid=Path(ref['saved_grid']);assert sha(grid)==ref['saved_grid_sha256']
   with np.load(grid) as d:z=d['height_m'];eligible=(masks[ident+'_proposed'].copy() if ident+'_proposed' in masks else d['previous_approved'].copy());prior=d['previous_approved'];core=d['original_core']
   assert np.all(eligible[prior]);sy,sx=np.nonzero(core);assert len(sy)==240*240;origin=[int(sy.min()),int(sx.min())]
   permitted=F._earth_eligible_source_windows(eligible,z.shape,(240,240));assert permitted[tuple(origin)]
   metric={k:np.full(z.shape,val,np.float32) for k,val in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};valid=np.ones(z.shape,bool)
   labels,graph,features=S.complete_source_features(z,valid,eligible,metric,np.full(z.shape,.025**2),.09)
   contexts=[]
   for feature in features['features']:
    y0,y1,x0,x1=feature['bbox_yxyx'];ry,rx=feature['receiver_yx'];box=[min(y0,ry)-48,max(y1,ry+1)+48,min(x0,rx)-48,max(x1,rx+1)+48];a0,a1,b0,b1=box
    complete=a0>=0 and b0>=0 and a1<=z.shape[0] and b1<=z.shape[1] and eligible[a0:a1,b0:b1].all()
    if complete:contexts.append(dict(label=feature['label'],bbox_yxyx=box,branch_area_km2=feature['area_km2'],context_area_km2=(a1-a0)*(b1-b0)*.025**2,context_cells=(a1-a0)*(b1-b0),relief_m=feature['relief_above_outlet_m']))
   contexts.sort(key=lambda r:(-r['branch_area_km2'],r['label']));p=out/(ident+'_bindings.npz')
   with p.open('xb') as f:np.savez_compressed(f,eligible=eligible,labels=labels,receivers=graph['receivers']);f.flush();os.fsync(f.fileno())
   with np.load(p) as d:assert np.array_equal(d['labels'],labels) and np.array_equal(d['receivers'],graph['receivers']) and np.array_equal(d['eligible'],eligible)
   row=dict(id=ident,grid=str(grid),grid_sha256=sha(grid),binding=str(p),binding_sha256=sha(p),step_m=25.,accepted_window_yx=origin,eligible_area_km2=float(eligible.sum()*.025**2),complete_sampling_windows=int(permitted.sum()),feature_inventory=features,whole_contexts=contexts,context_collar_m=1200.,context_basis='Existing broad-band 600-1200m comparison Gaussian support (48 cells); full bounding rectangle retains intervening slopes/ridges. Not a physical-bank-width rule.',source=ref['source'],geometry=ref['geometry'],imagery=ref['imagery'])
   save(ident+'_INVENTORY.json',row);rows.append(dict(id=ident,inventory=str(out/(ident+'_INVENTORY.json')),inventory_sha256=sha(out/(ident+'_INVENTORY.json')),eligible_area_km2=row['eligible_area_km2'],complete_sampling_windows=row['complete_sampling_windows'],whole_context_count=len(contexts),largest_whole_contexts=contexts[:6],raw_eligible_pits=features['raw_eligible_pits']))
   print(ident,'complete contexts',len(contexts),'largest',contexts[:1],time.monotonic()-started,flush=True)
 for entry in (ledger['profile_repair_review'],ledger['production_receiving_plan']['single_grid_review']):assert sha(root/entry['surface'])==entry['surface_sha256']
 save('READBACK.json',dict(status='SOURCE_INCLUSION_QUALIFIED; CONNECTED_ADAPTATION_NOT_YET_DEMONSTRATED',references=rows,source_approval_masks_sha256=approval['approved_masks_sha256'],producer_sha256=sha(F.__file__),inventory_producer_sha256=sha(S.__file__),accepted_pilot_controls_unchanged=True,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Source graph completeness does not certify natural valley banks or absence of artificial features.','Whole contexts must survive actual recomposition and fitting.','Expanded coverage and new offsets alone do not qualify novelty.']))
 print('inventory complete',time.monotonic()-started,flush=True)
