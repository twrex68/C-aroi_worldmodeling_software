"""Admit only completed context schedules to native-return production or verification."""
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
mode=sys.argv[1];assert mode in ('build','verify');held('context_schedules_v1')
cfg=read(P+'carrand_context_region_125_full_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
r,rr=passed('carrand_local_inputs_verified_v1');working=read(r['result']['control']['path'])
cfg['inputs']=dict(runtime_probe=cfg['inputs']['runtime_probe'],working_inputs=r['result']['control'],boundary_hold=ref(CHAIN+'HOLD_context_schedules_v1.json'),boundary_ack=ref(CHAIN+'ACK_context_schedules_v1.json'))
cfg['execution']['phase']='policy-check';cfg['execution']['prerequisites']=[dict(stage='working_inputs',receipt=rr,control=r['result']['control'])]
cfg['regions']=[]
for row in sorted(working['regions'],key=lambda r:r['initial_region']):
    region=row['initial_region'];stem=('carrand_local_region_%03d_full_v1' if region in (165,213) else 'carrand_context_region_%03d_full_v1')%region
    r,rr=passed(stem);g=read(r['result']['control']['path'])
    assert g['raw_growth_complete'] and g['completed_steps']==g['inherited_total_steps'] and g['inputs']['fine_grid']==row['control']
    cfg['regions'].append(dict(initial_region=region,receipt=rr,control=r['result']['control']))
    cfg['execution']['prerequisites'].append(dict(stage='complete_context_%03d'%region,receipt=rr,control=r['result']['control']))
assert len(cfg['regions'])==51
stem='carrand_context_native_returns_v1';module='return_carrand_context_regions_v1'
if mode=='verify':
    r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='candidate_return',receipt=rr,control=r['result']['control']))
    stem='carrand_context_native_returns_verified_v1';module='verify_carrand_context_returns_v1'
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'))
sources={r['path']:r for r in deps['sources']}
for n in ('return_carrand_context_regions_v1','verify_carrand_context_returns_v1','prepare_carrand_context_returns_v1','carrand_fit_region_native_source_v1','carrand_fit_region_native_source_v2','saral_driver_controls_v1','saral_driver_controls_v2'):
    sources[T+n+'.py']=ref(T+n+'.py')
deps['sources']=[sources[k] for k in sorted(sources)]
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
