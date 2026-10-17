"""Native branch admission: explicit identity-grid proof, unchanged600-step schedule."""
import datetime,sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_native_worker_v1 import validate_policy
mode=sys.argv[1];assert mode in ('hold','first','reference','recovery')
tag='native195_growth_v1'
if mode=='hold':
    identity=current();save(CHAIN+'HOLD_'+tag+'.json',dict(controller_pid=identity['pid'],creation_filetime=identity['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Serial native195 erosion pilot, exact recovery and bounded continuation comparison. Finish active main erosion before acknowledging. No resampling or Gaussian return.'))
    print(identity);raise SystemExit(0)
state=held(tag);base=read(P+'carrand_fit_region_121_growth_step_v1.json')
native,nr=passed('carrand_native195_inputs_verified_v1');trunk,tr=passed('carrand_native195_trunk_verified_v1');checkpoint,cr=passed('carrand_floor_recovery_verified_v1')
cfg=dict(worker_api='profile',initial_region=195,inputs=dict(runtime_probe=base['inputs']['runtime_probe'],engine=base['inputs']['engine'],driver=base['inputs']['driver'],native_inputs=native['result']['control'],native_trunk_proof=trunk['result']['control'],boundary_hold=ref(CHAIN+'HOLD_'+tag+'.json'),boundary_ack=ref(CHAIN+'ACK_'+tag+'.json')),execution=dict(base['execution']))
cfg['execution']['phase']='recovery' if mode=='recovery' else 'growth'
# Explicit native-grid gate: no interpolation or Gaussian-return claim.
cfg['execution']['prerequisites']=[dict(stage='native_grid',receipt=nr,control=native['result']['control']),dict(stage='native_trunk',receipt=tr,control=trunk['result']['control']),dict(stage='checkpoint',receipt=cr,control=checkpoint['result']['control'])]
for stage,stem0 in (('native_source','carrand_growth_preparation_inputs_v1'),('driver_preparation','carrand_growth_native_verified_v1')):
    r,rr=passed(stem0);cfg['execution']['prerequisites'].append(dict(stage=stage,receipt=rr,control=r['result']['control']))
refs=[cfg['inputs'][k] for k in ('native_inputs','native_trunk_proof','engine','driver')]+[ref(T+n+'.py') for n in ('grow_carrand_native195_v1','saral_driver_growth_state_v4','carrand_erosion_floor_v2')]
cfg['algorithm_signature']='carrand-native195-growth-v1|'+'|'.join(r['sha256'] for r in refs)
module='grow_carrand_native195_v1';stem='carrand_native195_prefix025_v2';cfg.update(chunk_steps=25,target_step=25)
if mode=='reference':
    stem='carrand_native195_reference050_v2';cfg.update(chunk_steps=50,target_step=50)
if mode=='recovery':
    r,rr=passed(stem);cfg['inputs'].update(previous_growth=r['result']['control'],original_worker=ref(T+module+'.py'))
    cfg['execution']['prerequisites'].append(dict(stage='growth',receipt=rr,control=r['result']['control']))
    module='verify_carrand_native195_recovery_v1';stem='carrand_native195_recovery_v2'
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'))
deps=read(base['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
native_cfg=read(P+'carrand_native195_inputs_verified_v1.json')
for r in read(native_cfg['inputs']['provenance_dependencies']['path'])['sources']:sources[r['path']]=r
for n in ('prepare_carrand_native195_growth_v2','carrand_native_scope_validation_v1','launch_carrand_native_worker_v1','stage_carrand_native195_admission_v1','grow_carrand_native195_v1','carrand_growth_bank_checks_v1'):
    sources[T+n+'.py']=ref(T+n+'.py')
if mode=='recovery':sources[T+module+'.py']=ref(T+module+'.py')
sources['v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py']=ref('v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py')
deps['sources']=[sources[k] for k in sorted(sources)]
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
