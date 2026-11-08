"""Provisional holistic placement on the accepted production control grid.
Reuse all approved GIS neighborhoods; never freeze contributor-only masks.
No context candidate, physical erosion or final terrain admission.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,runpy,time,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_holistic_seed_20261103';work=ev/'_w_phs_20261103'
out.mkdir();work.mkdir();(out/'samples').mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,data):
 path=out/name
 with path.open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(path) as d:
  assert set(d.files)==set(data)
  for key,value in data.items():assert np.array_equal(d[key],value,equal_nan=True)
 return sha(path)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 import cearoi_s12_sheet_geom_v3 as G
 import cearoi_f5_metrics_v4 as M
 ledger=read(ev/'repair25_approved_cycle_20261101.json')
 assert ledger['production_receiving_plan']['single_grid_review']['status']=='AUTHOR_ACCEPTED_SOURCE_CONTROL_FIELD'
 assert ledger['production_receiving_plan']['exact_pilot_embedding_required'] is False
 assert ledger['new_execution_seconds_remaining']>7200 and ledger['layout_cap']-ledger['layout_baseline']-ledger['new_layouts']>=4
 assert read(ev/'production_parent_fit_20261103/READBACK.json')['status']=='PARENT_MASK_NUMERICAL_CAPACITY_PASS_NOT_TERRAIN'
 for version in (101,102):runpy.run_path(str(root/f'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v{version}.py'))
 import l3_plains_stage_v101 as old
 import l3_plains_stage_v102 as F
 def functions(mod):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(mod.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 aa=functions(old);bb=functions(F);same=[k for k in aa if k not in ('prepare_distinct_earth_target_neighbourhoods','prepare_holistic_earth_seed')]
 assert all(aa[k]==bb[k] for k in same)
 # Observer must neither alter selection nor mutate a live field.
 h,w=250,1000;y=np.arange(h)[:,None];x=np.arange(w)[None,:];base=200.+.003*x-.002*y
 free=np.zeros((h,w),bool);free[2:-2,2:-2]=True;centres=[[120,xx] for xx in (120,270,420,570,720,870)]
 sy=np.arange(240)[:,None];sx=np.arange(240)[None,:]
 banks=[dict(id='analytic_'+str(i),height_m=30*np.sin((sx+i*7)/37)+20*np.cos((sy+i*3)/53),step_m=25.,accepted_window_yx=[0,0]) for i in range(6)]
 args=(base,free,banks,np.full(h,24.9),25.,centres,'durable_sampling_fixture')
 a,qa=old.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True);observed=[]
 def test_observer(record,sampled):
  observed.append((record['unit_id'],sampled.shape,record['rng_state_after_selection']))
  record['unit_id']=-999;sampled[:]=np.nan
 b,qb=F.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True,placement_observer=test_observer)
 assert qa==qb and all(np.array_equal(a[k],b[k]) for k in a) and len(observed)==len(qa['placements'])
 shifted,tq=F.translate_earth_seed_to_anchor(base,np.zeros_like(free),[124,499],308.0863342285156,[b['id'] for b in banks])
 assert shifted[124,499]==308.0863342285156
 delta=max(float(np.max(abs(np.diff(shifted,axis=k)-np.diff(base,axis=k)))) for k in (0,1));assert delta<1e-11
 protected=np.zeros_like(free);protected[10,10]=True
 try:F.translate_earth_seed_to_anchor(base,protected,[124,499],308.0863342285156,[b['id'] for b in banks])
 except ValueError:pass
 else:raise AssertionError('Authored-feature overlap allowed')
 write('FIXTURES.json',dict(status='PASS',inherited_functions_exact=len(same),observer_fields_and_report_bit_exact=True,
  callback_mutation_isolated=True,complete_sample_receipts=len(observed),translation_max_gradient_change_m=delta,authored_overlap_refused=True,producer_sha256=sha(F.__file__)))
 del a,b,qa,qb,base,free,banks,shifted
 print('observation/default/datum checks passed',flush=True)
 started=time.perf_counter();src=ev/'production_single_support_20261103';sr=read(src/'READBACK.json')
 assert sha(src/'read_support.npz')==sr['payload_sha256']=='c8c908f70c3d9501005a62b53df70296f40ed9dbcdffb225d267b0ea8b701863'
 frame=sr['frame']
 with np.load(src/'read_support.npz') as d:
  base=d['baseline_m'];valid=d['valid'];analysis=d['native_basin_locator'];authored=d['authored_protected'];water=d['water']
 assert valid.all() and not authored.any() and not water.any() and base.size<=ledger['cell_cap']
 source=ev/'source_extent_proposal_20261101_r2';receipt=read(source/'READBACK.json')
 assert sha(source/'source_context.npz')==receipt['payload_sha256']
 quals=read(ev/'distinct_context_20261101/READBACK.json')['qualification'];banks=[]
 with np.load(source/'source_context.npz') as d:
  for qual in quals:
   ident=qual['id'];mask=d[ident+'_proposed'];yy,xx=np.nonzero(mask);z=d[ident+'_height_m'][yy.min():yy.max()+1,xx.min():xx.max()+1].copy()
   assert np.isfinite(z).all()
   banks.append(dict(id=ident,height_m=z,step_m=25.,accepted_window_yx=qual['accepted_window_yx']))
 g=G.sheet_geom('lp',frame=frame);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]));dy,dx=g.nt.step_km(lat)
 dx=np.broadcast_to(dx,lat.shape)*1000;dy=float(np.max(np.asarray(dy)))*1000
 assert max(float(dx.max()),dy)<=25.
 feature_key='rolling_dendritic:LP-E024:parent_3470_5457:25m:production_initial'
 write('INPUTS.json',dict(status='PROVISIONAL_PLACEMENT_PREFLIGHT',frame=frame,source_sha256=receipt['payload_sha256'],
  support_sha256=sr['payload_sha256'],producer_sha256=sha(F.__file__),script_sha256=sha(__file__),feature_key=feature_key,
  reference_ids=[b['id'] for b in banks],physical_anchor_yx=sr['anchor_yx'],physical_anchor_height_m=sr['retained_physical_anchor_height_m'],
  protected_or_water_overlap=False,physical_steps=0,terrain_attempts=0,source_contributor_masks_used=False,
  limitation='Read frame and catchment locator are not final editable/fixed bank boundaries.'))
 saved_samples=[];hashes={}
 def persist_sample(record,sampled):
  uid=record['unit_id'];path=out/'samples'/f'sample_{uid:04d}.npz'
  # Preserve each completed physical sample and selection/RNG receipt. No
  # unproven automatic resume or discarded completed samples after failure.
  with path.open('xb') as f:np.savez_compressed(f,sampled_m=sampled,record_json=np.array(json.dumps(record)));f.flush();os.fsync(f.fileno())
  saved_samples.append(dict(unit_id=uid,path=str(path.relative_to(out)),sha256=sha(path),source_reference=record['reference_id']))
  if uid%25==0:print(json.dumps(dict(phase='source_samples',completed=uid,seconds=time.perf_counter()-started)),flush=True)
 def persist_context(arrays,report,free):
  hashes['context_sha256']=pack('source_context.npz',arrays)
  report.update(payload_sha256=hashes['context_sha256'],qualification=quals,source_bank_sha256=receipt['payload_sha256'])
  write('CONTEXT.json',report);write('SAMPLE_MANIFEST.json',dict(samples=saved_samples,inputs_sha256=sha(out/'INPUTS.json')))
  print(json.dumps(dict(phase='context_durable',windows=len(report['placements']),seconds=time.perf_counter()-started)),flush=True)
 arrays,report=F.prepare_holistic_earth_seed(base,valid,analysis,banks,dx,dy,feature_key,context_observer=persist_context,bounded_allocation=True,placement_observer=persist_sample)
 raw=arrays['seed_m'];raw_sha=pack('unbound_seed.npz',dict(seed_m=raw))
 aligned,alignment=F.translate_earth_seed_to_anchor(raw,authored,sr['anchor_yx'],sr['retained_physical_anchor_height_m'],[b['id'] for b in banks])
 gradient_delta=0.
 for y0 in range(0,base.shape[0]-1,64):
  y1=min(y0+65,base.shape[0]);gradient_delta=max(gradient_delta,float(np.max(abs(np.diff(raw[y0:y1],axis=0)-np.diff(aligned[y0:y1],axis=0)))),float(np.max(abs(np.diff(raw[y0:y1],axis=1)-np.diff(aligned[y0:y1],axis=1)))))
 assert gradient_delta<1e-9
 seed_sha=pack('seed.npz',dict(seed_m=aligned,mutable=arrays['mutable'],analysis=analysis))
 comparisons=[];samples={};owner=arrays['context_owner'];core=arrays['core_owner'];texture=arrays['source_texture_m']
 for p in report['context']['placements'][:6]:
  ident=p['reference_id'];uid=p['unit_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same_owner=owner[sl]==uid;region=core[sl]==uid;rows=[]
  for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
   radius=int(hi/.025+.5);safe=region&(ndimage.minimum_filter(same_owner.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
   if not safe.any():rows.append(dict(band_km=[lo,hi],status='UNSUPPORTED'));continue
   key=f'{lo}-{hi}km';ss=M.band_rms(texture[sl],.025,[(lo,hi)],safe)[key];tt=M.band_rms(aligned[sl],.025,[(lo,hi)],safe)[key]
   rows.append(dict(band_km=[lo,hi],source_std_m=ss,terrain_std_ratio=tt/ss,supported_cells=int(safe.sum())))
  comparisons.append(dict(id=ident,unit_id=uid,bands=rows))
  samples.update({ident+'_source':texture[sl],ident+'_terrain':aligned[sl],ident+'_baseline':base[sl],ident+'_owner':same_owner,ident+'_core':region})
 comparison_sha=pack('comparison_samples.npz',samples)
 with np.load(src/'read_support.npz') as d:floor=d['minimum_m']
 below=int(np.sum(aligned<floor));ay,ax=sr['anchor_yx'];assert aligned[ay,ax]==sr['retained_physical_anchor_height_m']
 accepted=ledger['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 report.update(frame=frame,support_path=str(src/'read_support.npz'),support_sha256=sr['payload_sha256'],unbound_seed_sha256=raw_sha,
  seed_sha256=seed_sha,context_sha256=hashes['context_sha256'],comparison_sha256=comparison_sha,comparisons=comparisons,
  datum_alignment=alignment,maximum_translation_gradient_delta_m=gradient_delta,physical_anchor_exact=True,
  below_floor_cells=below,minimum_height_m=float(aligned.min()),maximum_height_m=float(aligned.max()),
  qualification=quals,source_bank_sha256=receipt['payload_sha256'],producer_sha256=sha(F.__file__),reference_ids=[b['id'] for b in banks],
  full_source_context_pixels=int((owner>0).sum()),analysis_pixels=int(analysis.sum()),source_contributor_masks_used=False,
  accepted_pilot_sha256=accepted['surface_sha256'],generated_core_pixels_fixed=False,natural_bank_coverage_qualified=False,
  boundary_role='Numerical outer samples move with the rigid datum translation; no geographic fitting boundary is approved.',
  layouts=0,terrain_attempts=0,elapsed_seconds=time.perf_counter()-started)
 write('READBACK.json',report)
 print(json.dumps(dict(status=report['status'],elapsed_seconds=report['elapsed_seconds'],below_floor_cells=below,comparisons=comparisons)),flush=True)
