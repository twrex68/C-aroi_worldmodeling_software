"""Bind localized return controls into real region165/213 erosion and recovery."""
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

def setup():
    s=(ROOT/T/'grow_carrand_fit_region_step_v3.py').read_text(encoding='utf-8')
    s=s.replace('from carrand_native_return_v1 import original_return','from carrand_local_native_return_v1 import local_return')
    needle="    bank=load_bank_mask(control)"
    assert needle in s
    s=s.replace(needle,"    with np.load(bound(control['start_payload']),allow_pickle=False) as p:\n        repair_y=p['repair_native_y'];repair_x=p['repair_native_x'];repair_start=p['repair_native_start_m']\n    return_native=lambda state,driver,shape:local_return(state,z,driver,shape,repair_y,repair_x,repair_start)\n"+needle)
    s=s.replace('returned,operator=original_return(current,','returned,operator=return_native(current,').replace('CARRAND_FIT_REGION_GROWTH_STEP_v3','CARRAND_FIT_REGION_GROWTH_STEP_v4')
    s=s.replace('        fixed_bank_cells=int(bank.sum()),model_cells=', '        localized_return_repair_cells=len(repair_y),fixed_bank_cells=int(bank.sum()),model_cells=')
    compile(s,'local_growth','exec')
    with (ROOT/T/'grow_carrand_fit_region_step_v4.py').open('xb') as f:f.write(s.encode('utf-8'))
    s=(ROOT/T/'verify_carrand_fit_region_recovery_v3.py').read_text(encoding='utf-8')
    s=s.replace('from carrand_native_return_v1 import original_return','from carrand_local_native_return_v1 import local_return')
    s=s.replace('returned,operator=original_return(expected,',"returned,operator=namespace['return_native'](expected,").replace('CARRAND_FIT_REGION_RECOVERY_VERIFIED_v3','CARRAND_FIT_REGION_RECOVERY_VERIFIED_v4')
    compile(s,'local_recovery','exec')
    with (ROOT/T/'verify_carrand_fit_region_recovery_v4.py').open('xb') as f:f.write(s.encode('utf-8'))
    print('Localized first-step/recovery workers staged; engine unchanged.')

def prepare(region,stage):
    assert region in (165,213) and stage in ('first','recovery');held('growth_native195_v1')
    base=read(P+'carrand_fit_region_121_growth_step_v1.json');verified,vr=passed('carrand_local_inputs_verified_v1');batch=read(verified['result']['control']['path']);row=next(r for r in batch['regions'] if r['initial_region']==region);grid=read(row['control']['path'])
    local,lr=passed('carrand_local_return_verified_v1');checkpoint,cr=passed('carrand_floor_recovery_verified_v1')
    cfg=dict(worker_api='profile',initial_region=region,inputs=dict(runtime_probe=base['inputs']['runtime_probe'],engine=base['inputs']['engine'],driver=base['inputs']['driver'],fine_grid=row['control'],fine_start=grid['inputs']['fine_start'],native_geometry=grid['inputs']['geometry'],boundary_hold=ref(CHAIN+'HOLD_growth_native195_v1.json'),boundary_ack=ref(CHAIN+'ACK_growth_native195_v1.json'),checkpoint_proof=checkpoint['result']['control'],local_return_proof=local['result']['control']),execution=dict(base['execution']))
    cfg['execution']['prerequisites']=[dict(stage='resampling',receipt=vr,control=verified['result']['control']),dict(stage='localized_return',receipt=lr,control=local['result']['control']),dict(stage='checkpoint',receipt=cr,control=checkpoint['result']['control'])]
    for name,stem0 in (('native_source','carrand_growth_preparation_inputs_v1'),('driver_preparation','carrand_growth_native_verified_v1')):
        receipt,receipt_ref=passed(stem0);cfg['execution']['prerequisites'].append(dict(stage=name,receipt=receipt_ref,control=receipt['result']['control']))
    refs=[row['control'],cfg['inputs']['engine'],cfg['inputs']['driver']]+[ref(T+n+'.py') for n in ('grow_carrand_fit_region_step_v4','carrand_local_native_return_v1','saral_driver_growth_state_v4','carrand_erosion_floor_v2')]
    cfg['algorithm_signature']='carrand-local-return-growth-v1|'+'|'.join(r['sha256'] for r in refs)
    module='grow_carrand_fit_region_step_v4';stem='carrand_local_region_%03d_growth_v2'%region
    if stage=='recovery':
        r,rr=passed(stem);cfg['inputs']['previous_growth']=r['result']['control'];cfg['inputs']['original_worker']=ref(T+module+'.py');cfg['execution']['prerequisites'].append(dict(stage='growth',receipt=rr,control=r['result']['control']));module='verify_carrand_fit_region_recovery_v4';stem='carrand_local_region_%03d_recovery_v2'%region
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));cfg['execution']['phase']='recovery' if stage=='recovery' else 'growth'
    deps=read(base['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in ('grow_carrand_fit_region_step_v4','verify_carrand_fit_region_recovery_v4','carrand_local_native_return_v1','prepare_carrand_local_growth_v2'):sources[T+n+'.py']=ref(T+n+'.py')
    other=read(P+'carrand_local_inputs_verified_v1.json')
    for r in read(other['inputs']['provenance_dependencies']['path'])['sources']:sources[r['path']]=r
    deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')

if __name__=='__main__':
    if sys.argv[1]=='setup':setup()
    else:prepare(int(sys.argv[1]),sys.argv[2])
