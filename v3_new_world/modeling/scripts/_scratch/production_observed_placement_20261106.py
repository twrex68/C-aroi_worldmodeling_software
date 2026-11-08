"""Actual-grid placement engineering; no terrain integration or Earth reconstruction.
Reuse F109/F110, accepted banks/control/support. Preserve each completed placement.
"""
from pathlib import Path
import os,json,hashlib,contextlib,runpy,ast,time,traceback,sys
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
suffix=sys.argv[1] if len(sys.argv)>1 else '';assert suffix in ('','_r2','_r3','_r4','_r5')
out=ev/('production_observed_placement_20261106'+suffix);work=ev/('_w_pop_20261106'+suffix);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=read(ev/'repair25_approved_cycle_20261101.json');approval=ledger['production_focused_plan_20261106']['source_observation_review'];assert approval['approved']
 assert sha(approval['source_readback'])==approval['source_readback_sha256']
 if not (s/'l3_plains_stage_v110.py').exists():runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v110.py'))
 import l3_plains_stage_v109 as old
 import l3_plains_stage_v110 as F
 if suffix=='_r4':
  runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v111.py'))
  import l3_plains_stage_v111 as F
 if suffix=='_r5':
  assert read(ev/'production_sampling_cost_20261106_r2/READBACK.json')['status']=='EXACT_STRUCTURED_MAP_CERTIFICATE_PASS'
  runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v113.py'))
  import l3_plains_stage_v113 as F
 import cearoi_s12_sheet_geom_v3 as G
 def funcs(m):return {n.name:n for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 aa,bb=funcs(old),funcs(F);changed={'prepare_distinct_earth_target_neighbourhoods','prepare_holistic_earth_seed'}
 separately_qualified={'verify_sampled_feature_map','sample_earth_cell_means'} if suffix=='_r5' else set()
 assert all(ast.dump(v)==ast.dump(bb[k]) for k,v in aa.items() if k not in changed|separately_qualified)
 # Remove only the explicit opt-in branch/argument to prove legacy code exact.
 for key in changed:
  n=bb[key]
  args,defaults=(n.args.kwonlyargs,n.args.kw_defaults) if n.args.kwonlyargs else (n.args.args,n.args.defaults)
  assert args[-1].arg=='observed_contexts';args.pop();assert defaults.pop().value is False
  if key=='prepare_distinct_earth_target_neighbourhoods':
   n.body=[v for v in n.body if not(isinstance(v,ast.If) and 'observed_contexts' in ast.unparse(v.test))]
  else:
   for call in ast.walk(n):
    if isinstance(call,ast.Call):call.keywords=[k for k in call.keywords if k.arg!='observed_contexts']
  assert ast.dump(n)==ast.dump(aa[key]),key+' legacy mutation'
 sr=read(ev/'production_single_support_20261103/READBACK.json');path=ev/'production_single_support_20261103/read_support.npz';assert sha(path)==sr['payload_sha256']
 window=[2600,3600,1400,3200];y0,y1,x0,x1=window
 with np.load(path) as f:base=f['baseline_m'][y0:y1,x0:x1].copy()
 support=ev/'production_fitting_support_20261106/fitting_support.npz';assert sha(support)=='5ada77b7459bcaae1bb8cad3a60b3c8aea4a7c8bb9e39e7c271c261470c7e947'
 with np.load(support) as f:free=f['adaptation_allowed'][y0:y1,x0:x1].copy()
 free[:2]=False;free[-2:]=False;free[:,:2]=False;free[:,-2:]=False
 g=G.sheet_geom('lp',frame=sr['frame']);lat,_=g.latlon(np.arange(y0,y1),np.zeros(y1-y0));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000;dy=float(np.max(np.asarray(dy)))*1000
 source=read(approval['source_readback']);banks=[]
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
 for r in source['references']:
  entry=r['source'];ident=r['id']
  for k in ('grid','binding','routing'):assert sha(entry[k])==entry[k+'_sha256']
  with np.load(entry['grid']) as f:z=f['height_m']
  with np.load(entry['binding']) as f:e=f['eligible']
  with np.load(entry['routing']) as f:labels=f['labels']
  banks.append(dict(id=ident,height_m=z,eligible=e,observed=e&~water.get(ident+'_mapped_water',np.zeros(z.shape,bool)),labels=labels,step_m=25.,contexts=r['viable_context_pool'],primary_label=r['selected_core']['label']))
 save('INPUTS.json',dict(window_yxyx=window,cell_count=base.size,frame=sr['frame'],source_readback_sha256=sha(approval['source_readback']),producer_sha256=sha(F.__file__),support_sha256=sha(support),legacy_default_ast_exact=True,unchanged_functions=len(aa)-2,terrain_attempts=0,layouts=0,physical_steps=0,role='Actual-grid support/ownership engineering; no integrated height field'))
 resume=None
 if suffix=='_r4':
  previous=ev/'production_observed_placement_20261106_r3';pi=read(previous/'INPUTS.json')
  assert pi['window_yxyx']==window and pi['source_readback_sha256']==sha(approval['source_readback']) and pi['support_sha256']==sha(support)
  resume=[json.loads(line) for line in (previous/'placements.jsonl').read_text().splitlines()]
  assert len(resume)==read(previous/'READBACK.json')['completed_placements']==284
 placements=[];start=time.perf_counter()
 def observe(record,sampled):
  placements.append(record)
  if suffix=='_r5':
   # Durable samples support future exact replay without repeated integration.
   with (out/('sample_%04d.npz'%record['unit_id'])).open('xb') as f:np.savez_compressed(f,sampled_m=sampled,record_json=np.array(json.dumps(record)));f.flush();os.fsync(f.fileno())
  with (out/'placements.jsonl').open('a') as f:f.write(json.dumps(record)+'\n');f.flush();os.fsync(f.fileno())
  if len(placements)%10==0:print('placements',len(placements),'seconds',time.perf_counter()-start,flush=True)
 try:
  arrays,report=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,[[250,300],[250,900],[250,1500],[750,300],[750,900],[750,1500]],'LP-E024:actual_observed_adapter',observed_contexts=True,placement_observer=observe,retained=resume)
 except Exception as exc:
  save('READBACK.json',dict(status='PLACEMENT_ENGINEERING_FAILED_NO_TERRAIN',error=str(exc),traceback=traceback.format_exc(),completed_placements=len(placements),elapsed_seconds=time.perf_counter()-start,terrain_attempts=0,layouts=0));raise
 else:
  with (out/'guidance.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  with np.load(out/'guidance.npz') as f:
   for k,v in arrays.items():assert np.array_equal(f[k],v)
  report.update(payload_sha256=sha(out/'guidance.npz'),elapsed_seconds=time.perf_counter()-start,terrain_attempts=0,layouts=0)
  save('READBACK.json',report)
