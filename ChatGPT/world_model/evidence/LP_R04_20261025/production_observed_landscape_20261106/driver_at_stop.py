"""Full accepted-grid source placement using the qualified existing F114 line.
No scalar terrain or drainage solve here. Durable source samples support exact
stopped-owner recovery; all historical attempts/outputs remain preserved.
"""
from pathlib import Path
import os,json,hashlib,contextlib,time,sys,traceback
import numpy as np
from scipy import ndimage
from collections import Counter
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_observed_landscape_20261106';work=ev/'_w_pol_20261106';assert len(sys.argv)==1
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
 import cearoi_s12_sheet_geom_v3 as G
 ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106'];approval=plan['source_observation_review']
 assert approval['approved'] and plan['fitting_support_review']['approved'] and not plan['earth_gap_resumption_allowed']
 assert ledger['new_execution_seconds_remaining']>=9000 and plan['additional_output_remaining_bytes']>=8*2**30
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
 available=analysis&free;centres=[]
 for bank,row in zip(banks,source['references']):
  a,b,c,d=row['selected_core']['bbox_yxyx'];radius=max(b-a,d-c)*12.5
  ry=int(np.ceil(radius/dy))+3;rx=int(np.ceil(radius/dx.min()))+3
  fits=ndimage.minimum_filter(available.astype(np.uint8),size=(2*ry+1,2*rx+1),mode='constant')>0
  if not fits.any():raise ValueError('Complete primary context does not fit accepted locator')
  distance=ndimage.distance_transform_edt(available,sampling=(dy,float(dx.min())));distance[~fits]=-1
  cy,cx=map(int,np.unravel_index(distance.argmax(),base.shape));centres.append([cy,cx]);available[cy-ry:cy+ry+1,cx-rx:cx+rx+1]=False
  print('comparison',bank['id'],cy,cx,flush=True);del fits,distance
 del available,valid,authored,water
 key='rolling_dendritic:LP-E024:parent_3470_5457:25m:observed_production'
 inputs=dict(status='FULL_SOURCE_GUIDANCE_PREPARATION_NOT_TERRAIN',frame=sr['frame'],cells=base.size,allowed_cells=int(free.sum()),analysis_cells=int(analysis.sum()),source_readback_sha256=approval['source_readback_sha256'],support_sha256=support['surface_sha256'],control_sha256=sr['payload_sha256'],producer_sha256=sha(F.__file__),script_sha256=sha(__file__),feature_key=key,centres_yx=centres,physical_anchor_yx=sr['anchor_yx'],physical_anchor_height_m=sr['retained_physical_anchor_height_m'],terrain_attempts=0,layouts=0,physical_steps=0,limits=dict(seconds=9000,memory_bytes=34359738368,output_bytes=8*2**30,cpu_count=4,min_free_bytes=68719476736))
 save('INPUTS.json',inputs);started=time.perf_counter();samples=[]
 def persist(record,sampled):
  uid=record['unit_id'];relative='samples/sample_%05d.npz'%uid
  digest=pack(relative,dict(sampled_m=sampled,record_json=np.array(json.dumps(record))))
  entry=dict(unit_id=uid,path=relative,sha256=digest,record=record);samples.append(entry)
  with (out/'samples.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n');f.flush();os.fsync(f.fileno())
  if uid%25==0:print(json.dumps(dict(phase='observed_samples',completed=uid,seconds=time.perf_counter()-started,centre_yx=record['centre_yx'])),flush=True)
 arrays,report=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,centres,key,observed_contexts=True,placement_observer=persist)
 assert np.array_equal(arrays['context_owner']>0,free)
 report.update(inputs_sha256=sha(out/'INPUTS.json'),payload_sha256=pack('guidance.npz',arrays),elapsed_seconds=time.perf_counter()-started,frame=sr['frame'],physical_anchor_untouched=True,accepted_pilot_untouched=True,terrain_attempts=0,layouts=0,physical_steps=0)
 groups=Counter((r['reference_id'],r['source_label']) for r in report['placements'] if r['complete_core'])
 report['complete_source_identity_census']=dict(distinct=len(groups),repeated=sum(v>1 for v in groups.values()),maximum_uses=max(groups.values()),interpretation='Seed-input use counts, not final regional structural novelty; source/target registration and final non-copy comparisons remain required.')
 save('READBACK.json',report)
 print(json.dumps(dict(status=report['status'],placements=len(samples),elapsed_seconds=report['elapsed_seconds'],identity_census=report['complete_source_identity_census'])),flush=True)
