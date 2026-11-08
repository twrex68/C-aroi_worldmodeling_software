"""Bounded retained-iterate qualification and concrete retry profile.
REUSE CHECK: accepted branch fixture, F54/F55 identical convex objective,
completion10 lifecycle and candidate1's stopped owner/STARTED/FAILURE payload.
No actual target solve, layout, terrain acceptance or retry launch.
"""
import copy,hashlib,json,os,time
from pathlib import Path
import numpy as np
import l3_plains_stage_v54 as OLD
import l3_plains_stage_v55 as F
import s13_complete_v10 as C
import cearoi_provenance_v1 as PV
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'fine_retry_preflight_20261101_r2';out.mkdir();started=time.perf_counter();scripts=root/'v3_new_world/modeling/scripts'
sha=PV.sha256;asset=lambda p:dict(path=str(p),sha256=sha(p));digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):
 p=out/name
 with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.flush();os.fsync(f.fileno())
 return p
fixture=ev/'branch_profile_20261101/fit';rec=json.loads((fixture/'READBACK.json').read_text(encoding='utf-8'));assert sha(fixture/'fitted.npz')==rec['payload_sha256']
with np.load(fixture/'fitted.npz') as d:base=d['base'];valid=d['valid'];free=d['free'];witness=d['witness'];edges=d['edges'];drops=d['drops'];accepted=d['fitted']
with np.load(ev/'branch_profile_20261101/composition/branch_input.npz') as d:gx=d['east_difference_m'];gy=d['south_difference_m']
args=(base,valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy));kw=dict(drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=rec['witness']['suggested_constraint_tolerance_m'],constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_solver_time_limit_s=30.)
null,nr=F.join_earth_gradients(*args,**kw);assert np.array_equal(null,accepted,equal_nan=True)
seed=(accepted-base)[free];seeded,sr=F.join_earth_gradients(*args,**kw,constraint_generation_seed=seed)
assert np.array_equal(seeded[~free],base[~free],equal_nan=True) and np.all(seeded.ravel()[edges[:,0]]>seeded.ravel()[edges[:,1]])
for bad in (seed[:-1],np.full(seed.shape,np.nan)):
 try:F.join_earth_gradients(*args,**kw,constraint_generation_seed=bad)
 except ValueError as e:assert 'Malformed retained constraint seed' in str(e)
 else:raise AssertionError('Malformed seed admitted')
prior=ev/'fine_pilot_admission_20261101_r2';cfg=json.loads((prior/'profile.json').read_text(encoding='utf-8'));candidate=Path(cfg['output']);failure=json.loads((candidate/'FAILURE.json').read_text(encoding='utf-8'));owner=json.loads((root/'ChatGPT/world_model/evidence/lp_rolling_gis_75m_20261101_candidate1_owner.result.json').read_text(encoding='utf-8'));start=json.loads((candidate/'STARTED.json').read_text(encoding='utf-8'))
assert owner['state']=='WORKER_FAILURE' and owner['accounting']['active_processes']==0 and failure['solver_history'][-1]['status']=='MaxTime' and start['inputs']==cfg['inputs']
checkpoint=candidate/'solver_return_05.npz'
with np.load(checkpoint) as d:correction=d['correction'];multipliers=d['multipliers']
with np.load(cfg['source']) as d:b=d['baseline_m'].astype(float)
with np.load(cfg['guard']) as d:f=d['allowed']
with np.load(cfg['witness']) as d:e=d['edges'];drop=d['drops']
assert correction.shape==(int(f.sum()),) and np.isfinite(correction).all() and multipliers.shape==(269697,)
z=b.copy();z[f]+=correction;slack=z.ravel()[e[:,0]]-z.ravel()[e[:,1]]-drop;tol=min(1e-7,float(drop.min())/4)
audit=dict(checkpoint_sha256=sha(checkpoint),free_variables=len(correction),full_constraints=len(e),violated_full_constraints=int(np.sum(slack<-tol)),near_active_or_violated=int(np.sum(slack<=tol)),minimum_slack_m=float(slack.min()),maximum_correction_m=float(np.max(abs(correction))),not_terrain=True)
newgen='lp_rolling_gis_75m_20261101_retry1';newout=root/'v3_new_world/modeling/intermediates/rf1'/newgen;profile=out/'profile.json';cfg['output']=str(newout);cfg['contract']=str(out/'contract.json');cfg['attempt']=2;cfg['retained_solver_seed']=str(checkpoint);cfg['after_review']=str(newout/'comparison')
cfg['inputs'].update({str(p):sha(p) for p in [checkpoint,candidate/'STARTED.json',candidate/'FAILURE.json']})
producer=scripts/'l3_plains_stage_v55.py';chain=scripts/'c1_s12_medium_chain_v50.py';code_paths={producer,chain,Path(cfg['inspector']),scripts/'c1_tracked_run_v4.py',Path(__file__).resolve()}
for p in list(code_paths):code_paths.update(PV.local_imports(p))
cfg['code']={str(p):sha(p) for p in sorted(code_paths)};save('profile.json',cfg)
contract=json.loads((prior/'contract.json').read_text(encoding='utf-8'));row=contract['stages']['stageF'];inv=json.loads(Path(row['family_inventory']['path']).read_text(encoding='utf-8'));inv['generation_id']=newgen;row['generation_id']=newgen;row['family_inventory']=asset(save('inventory.json',inv))
use=json.loads(Path(row['reference_usage_ledger']['path']).read_text(encoding='utf-8'));newentries=[]
for entry in use['entries']:
 if entry['status']=='planned':
  new=copy.deepcopy(entry);entry['status']='rejected';new['generation_id']=newgen;new['usage_id']=new['usage_id'].replace(':candidate1',':retry1');newentries.append(new)
use['entries'].extend(newentries);row['reference_usage_ledger']=asset(save('usage.json',use))
proof=json.loads((prior/'before_proof.json').read_text(encoding='utf-8'));command=['l3_plains_stage_v55.py','--fine-review',str(profile),'--out',str(newout)];proof['command_sha256']=digest(command);proof['input_hashes']=cfg['inputs'];overlap=C._earth_usage(row,contract['families'],row['families'],'stageF',lambda a:Path(a['path']));proof['reuse_assessment'].update(overlap);proof['retry_reason']='Same physical input field/reference comparison and exact QP; only retained numerical constraint-set initialization changes. Candidate1 MaxTime remains rejected.'
row['before']=asset(save('before_proof.json',proof));row['after']=dict(path=str(out/'after_proof.json'));save('contract.json',contract)
C.earth_reference_evidence(out/'contract.json','stageF','before',command,input_hashes=cfg['inputs'],project=root)
missing=[]
for p in [producer,*PV.local_imports(producer)]:
 h=sha(p);dest=PV.CODE_STORE/h[:2]/(h+p.suffix)
 if not dest.exists():missing.append(str(dest))
dirs=sorted({str(Path(p).parent) for p in missing if not Path(p).parent.exists()})
save('READBACK.json',dict(status='RETAINED_SEED_QUALIFIED_RETRY_NOT_LAUNCHED',default_exact=True,malformed_seed_refused=True,small_seeded_full_certificate=sr['downhill_constraints'],small_maximum_difference_m=float(np.max(abs(seeded[valid]-null[valid]))),small_objective_energy_difference=float(sr['edge_error_energy_after']-nr['edge_error_energy_after']),actual_checkpoint=audit,producer_sha256=sha(producer),chain_sha256=sha(chain),tracker_missing_code_paths=missing,tracker_missing_directories=dirs,seconds=time.perf_counter()-started,terrain_attempts=0))
print(json.dumps(dict(status='RETAINED_SEED_QUALIFIED_RETRY_NOT_LAUNCHED',checkpoint=audit,tracker_code_paths=len(missing),tracker_directories=len(dirs))),flush=True)
