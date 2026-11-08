"""Bind repaired same-equation continuation to existing lifecycle and tracker.
REUSE CHECK: retained-state preflight r2 metadata, completion10, chain53.
No terrain computation, new before image, or change to accepted source fields.
"""
import copy,hashlib,json,os,subprocess,sys,time
from pathlib import Path
import s13_complete_v10 as C
import cearoi_provenance_v1 as PV
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts';out=ev/'all_rows_profile_20261101';out.mkdir();started=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sha=PV.sha256
asset=lambda p:dict(path=str(p),sha256=sha(p));digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,value):
 p=out/name
 with p.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
 return p
prior=ev/'fine_retry_preflight_20261101_r2';cfg=read(prior/'profile.json');oldout=Path(cfg['output'])
owner=read(root/'ChatGPT/world_model/evidence/lp_rolling_gis_75m_20261101_retry1_owner.result.json');assert owner['state']=='WORKER_FAILURE' and owner['accounting']['active_processes']==0
prep=read(ev/'all_rows_preflight_20261101/READBACK.json');assert prep['actual_terrain_attempts']==0 and prep['fixture']['default_exact']
for key,digest_ in cfg['inputs'].items():assert sha(key)==digest_
generation='lp_rolling_gis_75m_20261101_allrows1';target=root/'v3_new_world/modeling/intermediates/rf1'/generation;assert not target.exists()
cfg.pop('retained_solver_seed');cfg.update(output=str(target),contract=str(out/'contract.json'),attempt=3,solver_seconds=550,all_constraints_initially=True,after_review=str(target/'comparison'),retry_limit=2,authority='Author Proceed after diagnosed failed retry and qualified repair, 1 November; one repaired same-equation continuation, existing time/resource limits; no automatic additional attempt')
for p in (oldout/'FAILURE.json',oldout/'STARTED.json',ev/'all_rows_preflight_20261101/READBACK.json'):cfg['inputs'][str(p)]=sha(p)
producer=scripts/'l3_plains_stage_v58.py';chain=scripts/'c1_s12_medium_chain_v53.py';code={producer,chain,Path(cfg['inspector']),scripts/'c1_tracked_run_v4.py',Path(__file__).resolve()}
for p in list(code):code.update(PV.local_imports(p))
cfg['code']={str(p):sha(p) for p in sorted(code)}
assert cfg['code'][str(producer)]==prep['producer_sha256']
profile=save('profile.json',cfg);contract=read(prior/'contract.json');row=contract['stages']['stageF'];inventory=read(row['family_inventory']['path']);inventory['generation_id']=generation;row['generation_id']=generation;row['family_inventory']=asset(save('inventory.json',inventory))
usage=read(row['reference_usage_ledger']['path']);extra=[]
for entry in usage['entries']:
 if entry['status']=='planned':
  new=copy.deepcopy(entry);entry['status']='rejected';new['generation_id']=generation;new['usage_id']=new['usage_id'].replace(':retry1',':allrows1');extra.append(new)
assert len(extra)==6;usage['entries'].extend(extra);row['reference_usage_ledger']=asset(save('usage.json',usage))
proof=read(row['before']['path']);command=[producer.name,'--fine-review',str(profile),'--out',str(target)]
proof['command_sha256']=digest(command);proof['input_hashes']=cfg['inputs'];proof['reuse_assessment'].update(C._earth_usage(row,contract['families'],row['families'],'stageF',lambda a:Path(a['path'])))
proof['retry_reason']='Same physical fields/reference comparisons and exact QP; every constraint included initially, unnecessary screening omitted, exact state retained. Both historical failed attempts remain rejected.'
row['before']=asset(save('before_proof.json',proof));row['after']=dict(path=str(out/'after_proof.json'));save('contract.json',contract)
C.earth_reference_evidence(out/'contract.json','stageF','before',command,input_hashes=cfg['inputs'],project=root)
for p in (producer,chain):
 r=subprocess.run([sys.executable,'-B',str(p)],capture_output=True,text=True);assert r.returncode!=0 and 'HOLD' in r.stdout+r.stderr
save('READBACK.json',dict(status='FROZEN_ALL_ROWS_PROFILE_READY_NOT_LAUNCHED',producer_sha256=sha(producer),chain_sha256=sha(chain),profile_sha256=sha(profile),before_lifecycle_pass=True,default_hold=True,actual_terrain_attempts=0,seconds=time.perf_counter()-started))
print('Frozen all-rows continuation profile verified; no target launched.',flush=True)
