"""Full accepted-grid source placement using the qualified existing F114 line.
No scalar terrain or drainage solve here. Durable source samples support exact
stopped-owner recovery; all historical attempts/outputs remain preserved.
"""
from pathlib import Path
import os,json,hashlib,contextlib,time,sys,traceback,runpy
import numpy as np
from scipy import ndimage
from collections import Counter
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
suffix=sys.argv[1] if len(sys.argv)>1 else '';assert suffix in ('','_recovery','_recovery2')
out=ev/('production_observed_landscape_20261106'+suffix);work=ev/('_w_pol_20261106'+suffix)
out.mkdir();work.mkdir();(out/'samples').mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,arrays):
 path=out/name;tmp=path.with_suffix(path.suffix+'.tmp')
 with tmp.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 tmp.rename(path);return sha(path)
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_plains_stage_v114 as F
 if suffix=='_recovery2':
  runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v115.py'))
  import l3_plains_stage_v115 as F
 import cearoi_s12_sheet_geom_v3 as G
 ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106'];approval=plan['source_observation_review']
 assert approval['approved'] and plan['fitting_support_review']['approved'] and not plan['earth_gap_resumption_allowed']
 previous=ev/'production_observed_landscape_20261106';prior=None;retained=None;cached={};orphans=set();prior_seconds=0.
 if suffix:
  owner=root/'ChatGPT/world_model/evidence/production_observed_landscape_20261106_owner.result.json';stopped=read(owner)
  assert stopped['accounting']['active_processes']==0 and stopped['state']=='WORKER_FAILURE' and stopped['exit_code']==4294967295
  stop=read(previous/'INTENTIONAL_STOP.json');assert sha(stopped['start_record'])==stop['owner_start_sha256']
  assert read(ev/'production_resource_guard_20261106/READBACK.json')['status']=='PASS'
  prior_seconds=stopped['elapsed_seconds'];prior=read(previous/'INPUTS.json');assert prior['producer_sha256']==sha(s/'l3_plains_stage_v114.py')
  if suffix=='_recovery2':
   failed=read(root/'ChatGPT/world_model/evidence/production_observed_landscape_20261106_recovery_owner.result.json');assert failed['accounting']['active_processes']==0 and failed['state']=='WORKER_FAILURE'
   assert 'Replay source ownership changed' in (ev/'_w_pol_20261106_recovery/FAILURE.log').read_text()
   prior_seconds+=failed['elapsed_seconds']
 assert ledger['new_execution_seconds_remaining']>=9000-prior_seconds and plan['additional_output_remaining_bytes']>=8*2**30
 qualification=plan['actual_placement_engineering'];assert sha(root/qualification['producer'])==qualification['producer_sha256']
 assert sha(qualification['qualification'])==qualification['qualification_sha256']
 assert read(ev/'production_observed_recovery_20261106/READBACK.json')['status']=='ACTUAL_GRID_COVERAGE_CORE_IDENTITY_AND_CACHED_REPLAY_PASS'
 sr=read(ev/'production_single_support_20261103/READBACK.json');path=ev/'production_single_support_20261103/read_support.npz';assert sha(path)==sr['payload_sha256']
 with np.load(path) as f:base=f['baseline_m'];analysis=f['native_basin_locator'];valid=f['valid'];authored=f['authored_protected'];water=f['water']
 assert valid.all() and not authored.any() and not water.any() and base.size<=ledger['cell_cap']
 support=plan['fitting_support_review'];assert sha(support['surface'])==support['surface_sha256']
 with np.load(support['surface']) as f:free=f['adaptation_allowed'];fixed=f['authored_fixed']
 assert int(fixed.sum())==1 and fixed[tuple(sr['anchor_yx'])] and not free[tuple(sr['anchor_yx'])]
 g=G.sheet_geom('lp',frame=sr['frame']);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000;dy=float(np.max(np.asarray(dy)))*1000
 assert max(float(dx.max()),dy)<=25.
 assert sha(approval['source_readback'])==approval['source_readback_sha256'];source=read(approval['source_readback']);banks=[]
 path=ev/'source_water_inventory_20261106/water_overlap.npz';assert sha(path)=='dfd90804870a74ad42acdf035faabd5d84b88cf0672bed3debbab35225c73137'
 with np.load(path) as f:wm={k:f[k] for k in f.files}
 for row in source['references']:
  entry=row['source'];ident=row['id']
  for k in ('grid','binding','routing'):assert sha(entry[k])==entry[k+'_sha256']
  with np.load(entry['grid']) as f:z=f['height_m']
  with np.load(entry['binding']) as f:e=f['eligible']
  with np.load(entry['routing']) as f:labels=f['labels']
  banks.append(dict(id=ident,height_m=z,eligible=e,observed=e&~wm.get(ident+'_mapped_water',np.zeros(z.shape,bool)),labels=labels,step_m=25.,contexts=row['viable_context_pool'],primary_label=row['selected_core']['label']))
 # Reuse holistic placement's distance-to-support selection. Actual observed
 # context size replaces its old fixed3.6km comparison box. The locator chooses
 # comparison positions only; it does not become a fixed fitting boundary.
 available=analysis&free;centres=[] if prior is None else prior['centres_yx']
 for bank,row in ([] if prior is not None else zip(banks,source['references'])):
  a,b,c,d=row['selected_core']['bbox_yxyx'];radius=max(b-a,d-c)*12.5
  ry=int(np.ceil(radius/dy))+3;rx=int(np.ceil(radius/dx.min()))+3
  fits=ndimage.minimum_filter(available.astype(np.uint8),size=(2*ry+1,2*rx+1),mode='constant')>0
  if not fits.any():raise ValueError('Complete primary context does not fit accepted locator')
  distance=ndimage.distance_transform_edt(available,sampling=(dy,float(dx.min())));distance[~fits]=-1
  cy,cx=map(int,np.unravel_index(distance.argmax(),base.shape));centres.append([cy,cx]);available[cy-ry:cy+ry+1,cx-rx:cx+rx+1]=False
  print('comparison',bank['id'],cy,cx,flush=True);del fits,distance
 del available,valid,authored,water
 key='rolling_dendritic:LP-E024:parent_3470_5457:25m:observed_production'
 inputs=dict(status='FULL_SOURCE_GUIDANCE_PREPARATION_NOT_TERRAIN',frame=sr['frame'],cells=base.size,allowed_cells=int(free.sum()),analysis_cells=int(analysis.sum()),source_readback_sha256=approval['source_readback_sha256'],support_sha256=support['surface_sha256'],control_sha256=sr['payload_sha256'],producer_sha256=sha(F.__file__),script_sha256=sha(__file__),feature_key=key,centres_yx=centres,physical_anchor_yx=sr['anchor_yx'],physical_anchor_height_m=sr['retained_physical_anchor_height_m'],terrain_attempts=0,layouts=0,physical_steps=0,limits=dict(seconds=9000-prior_seconds,memory_bytes=34359738368,output_bytes=8*2**30,cpu_count=4,min_free_bytes=68719476736))
 if prior is not None:
  for field in ('frame','cells','allowed_cells','analysis_cells','source_readback_sha256','support_sha256','control_sha256','feature_key','centres_yx','physical_anchor_yx','physical_anchor_height_m'):assert inputs[field]==prior[field],field
  journal={};lines=(previous/'samples.jsonl').read_text().splitlines();torn_tail=None
  for i,line in enumerate(lines):
   try:entry=json.loads(line)
   except json.JSONDecodeError:
    assert i==len(lines)-1;torn_tail=hashlib.sha256(line.encode()).hexdigest();continue
   assert entry['unit_id'] not in journal;journal[entry['unit_id']]=entry
  receipts=[]
  for path in sorted((previous/'samples').glob('sample_*.npz')):
   with np.load(path) as f:record=json.loads(str(f['record_json']));assert f['sampled_m'].dtype==np.float64
   uid=record['unit_id'];assert uid==len(receipts)+1 and path.name=='sample_%05d.npz'%uid
   digest=sha(path)
   if uid in journal:assert digest==journal[uid]['sha256'] and record==journal[uid]['record']
   else:orphans.add(uid)
   cached[uid]=dict(path=path,sha256=digest,record=record);receipts.append(record)
  assert len(orphans)<=1 and (not orphans or max(orphans)==len(receipts)) and set(journal).issubset(cached)
  def load_sample(record):
   uid=record['unit_id'];entry=cached[uid];assert sha(entry['path'])==entry['sha256'] and record==entry['record']
   with np.load(entry['path']) as f:sample=f['sampled_m'];assert json.loads(str(f['record_json']))==record
   if uid in orphans:
    # At most the final fsynced/renamed sample can precede its journal commit.
    # Check it numerically once; do not discard or recompute the verified prefix.
    y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];yy=np.arange(y0-2,y1+2)[:,None];xx=np.arange(x0-2,x1+2)[None,:]
    xy=np.stack((np.broadcast_to(xx-cx,(len(yy),xx.shape[1]))*dx[y0-2:y1+2,None],np.broadcast_to(-(yy-cy)*dy,(len(yy),xx.shape[1]))),-1)
    rotations=[np.array(r) for r in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))];a,b,c,d=record['source_window_yxyx'];bank=banks[record['bank_index']]
    mapped=xy@rotations[record['quarter_turn']].T+np.array([(d-c-1)*12.5,-(b-a-1)*12.5])
    expected,receipt=F.sample_earth_cell_means(bank['height_m'][a:b,c:d],25.,bank['observed'][a:b,c:d],xy,mapped,allow_unobserved=True,structured_rows=True)
    assert np.array_equal(sample,expected,equal_nan=True) and receipt==record['sampling']
   return sample,record['sampling']
  retained=dict(placements=receipts,sample_loader=load_sample)
  inputs['recovery']=dict(prior_input_sha256=sha(previous/'INPUTS.json'),prior_owner_sha256=sha(owner),prior_seconds=prior_seconds,cached_samples=len(receipts),orphan_final_samples=list(orphans),torn_tail_sha256=torn_tail,clock_reset=False,terrain_equations_and_inputs_unchanged=True,recovery_coordinate_correction=suffix=='_recovery2',prior_producer_sha256=prior['producer_sha256'])
 save('INPUTS.json',inputs);started=time.perf_counter();samples=[]
 def persist(record,sampled):
  uid=record['unit_id'];relative='samples/sample_%05d.npz'%uid
  if uid in cached:
   relative=str(cached[uid]['path']);digest=cached[uid]['sha256']
  else:digest=pack(relative,dict(sampled_m=sampled,record_json=np.array(json.dumps(record))))
  entry=dict(unit_id=uid,path=relative,sha256=digest,record=record,replayed=uid in cached);samples.append(entry)
  with (out/'samples.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n');f.flush();os.fsync(f.fileno())
  if uid%25==0:print(json.dumps(dict(phase='observed_samples',completed=uid,seconds=time.perf_counter()-started,centre_yx=record['centre_yx'])),flush=True)
 arrays,report=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,centres,key,observed_contexts=True,placement_observer=persist,retained=retained)
 assert np.array_equal(arrays['context_owner']>0,free)
 report.update(inputs_sha256=sha(out/'INPUTS.json'),payload_sha256=pack('guidance.npz',arrays),elapsed_seconds=time.perf_counter()-started,frame=sr['frame'],physical_anchor_untouched=True,accepted_pilot_untouched=True,terrain_attempts=0,layouts=0,physical_steps=0)
 groups=Counter((r['reference_id'],r['source_label']) for r in report['placements'] if r['complete_core'])
 report['complete_source_identity_census']=dict(distinct=len(groups),repeated=sum(v>1 for v in groups.values()),maximum_uses=max(groups.values()),interpretation='Seed-input use counts, not final regional structural novelty; source/target registration and final non-copy comparisons remain required.')
 save('READBACK.json',report)
 print(json.dumps(dict(status=report['status'],placements=len(samples),elapsed_seconds=report['elapsed_seconds'],identity_census=report['complete_source_identity_census'])),flush=True)
