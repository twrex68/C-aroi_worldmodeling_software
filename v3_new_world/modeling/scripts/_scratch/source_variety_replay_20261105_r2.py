"""Actual ownership/source-selection replay; explicitly no terrain sampling.
REUSE CHECK: F103 selector, saved F102 context and previous full-frame sampler
receipts are the assets. Only the scientific sampler is replaced here by a
declared shape stub. Resulting arrays are discarded, never terrain evidence.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,collections
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'source_variety_replay_20261105_r2';work=ev/'_w_svr_20261105_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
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
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_plains_stage_v103 as F
 import cearoi_s12_sheet_geom_v3 as G
 prior=ev/'production_holistic_seed_20261103_r2';r=read(prior/'READBACK.json');ctx=read(prior/'CONTEXT.json');inputs=read(prior/'INPUTS.json')
 assert sha(r['support_path'])==r['support_sha256'] and sha(prior/'source_context.npz')==r['context_sha256']
 with np.load(r['support_path']) as d:base=d['baseline_m'];assert d['valid'].all() and not d['authored_protected'].any() and not d['water'].any()
 h,w=base.shape;free=np.ones(base.shape,bool);free[:2]=False;free[-2:]=False;free[:,:2]=False;free[:,-2:]=False
 g=G.sheet_geom('lp',frame=r['frame']);lat,_=g.latlon(np.arange(h),np.zeros(h));dy,dx=g.nt.step_km(lat);dy=float(np.max(np.asarray(dy)))*1000;dx=np.broadcast_to(dx,lat.shape)*1000
 source=ev/'source_extent_proposal_20261101_r2';sr=read(source/'READBACK.json');assert sha(source/'source_context.npz')==sr['payload_sha256'];banks=[]
 with np.load(source/'source_context.npz') as d:
  for q in ctx['qualification']:
   ident=q['id'];yy,xx=np.nonzero(d[ident+'_proposed']);z=d[ident+'_height_m'][yy.min():yy.max()+1,xx.min():xx.max()+1].copy()
   banks.append(dict(id=ident,height_m=z,step_m=25.,accepted_window_yx=q['accepted_window_yx']))
 def diagnostic_stub(z,step,eligible,xy,mapped):
  return np.zeros((xy.shape[0]-2,xy.shape[1]-2)),dict(status='DIAGNOSTIC_ZERO_STUB_NOT_PHYSICAL_SAMPLING')
 F.sample_earth_cell_means=diagnostic_stub;started=time.perf_counter();completed=[]
 def observe(record,sampled):
  completed.append(record['unit_id'])
  with (out/'selection_journal.jsonl').open('a') as f:
   f.write(json.dumps(record)+'\n');f.flush();os.fsync(f.fileno())
  if len(completed)%100==0:print('selection windows',len(completed),'seconds',time.perf_counter()-started,flush=True)
 arrays,q=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,[p['centre_yx'] for p in ctx['placements'][:6]],inputs['feature_key'],bounded_cover=True,placement_observer=observe,source_reuse_policy='frequency_area')
 with np.load(prior/'source_context.npz') as d:assert np.array_equal(arrays['context_owner'],d['context_owner']) and np.array_equal(arrays['core_owner'],d['core_owner'])
 assert len(q['placements'])==len(ctx['placements'])==len(completed)
 assert all(all(a[k]==b[k] for k in ('unit_id','centre_yx','bbox_yxyx','complete_core')) for a,b in zip(q['placements'],ctx['placements']))
 def counts(report):
  rows=[]
  for bank in banks:
   pp=[p for p in report['placements'] if p['reference_id']==bank['id']];keys=collections.Counter((tuple(p['source_window_yx']),p['quarter_turn']) for p in pp)
   rows.append(dict(id=bank['id'],placements=len(pp),distinct_window_orientation=len(keys),maximum_identical_window_orientation=max(keys.values()),eligible_area_km2=bank['height_m'].size*.025**2,orientation_counts=dict(collections.Counter(str(p['quarter_turn']) for p in pp))))
  return rows
 capacity=sum(b['height_m'].size*.025**2 for b in banks);del arrays
 write('SELECTION.json',q)
 write('READBACK.json',dict(status='METADATA_SELECTION_REPLAY_NOT_TERRAIN_OR_NOVELTY_PASS',producer_sha256=sha(F.__file__),source_context_sha256=r['context_sha256'],selection_sha256=sha(out/'SELECTION.json'),geometry_and_ownership_exact=True,sampling_stub_used=True,sampled_terrain_arrays_saved=False,windows=len(completed),old=counts(ctx),new=counts(q),old_spatial_uses=ctx['source_spatial_uses'],new_spatial_uses=q['source_spatial_uses'],eligible_source_area_km2=capacity,frame_area_per_source_area=29404.750590239913/capacity,parent_area_per_source_area=7714.518342732485/capacity,elapsed_seconds=time.perf_counter()-started,layouts=0,terrain_attempts=0,limitations=['Costs reduce concentration, not recognizable copied structure.','Source banks and raw heights are unchanged; no broader footprint was adopted.','No new saved terrain, fitting, erosion, drainage or fidelity evidence is produced.']))
 print('selection replay complete',flush=True)
