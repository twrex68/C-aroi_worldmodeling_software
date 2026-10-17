"""Require complete native600-step evolution before terminal return or verification."""
import sys
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
mode=sys.argv[1];assert mode in ('build','verify');held('native195_growth_v1')
cfg=read(P+'carrand_native195_segment_600_v1.json');r,rr=passed('carrand_native195_segment_600_v1');g=read(r['result']['control']['path'])
assert g['raw_growth_complete'] and g['completed_steps']==g['inherited_total_steps']==600
cfg['inputs']['growth']=r['result']['control'];cfg['execution']['phase']='policy-check';cfg['execution']['prerequisites']=[dict(stage='terminal_native_growth',receipt=rr,control=r['result']['control'])]
for key,stem in (('previous_returns','carrand_context_native_returns_v1'),('previous_returns_verified','carrand_context_native_returns_verified_v1')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
stem='carrand_native195_return_v1';module='return_carrand_native195_v1'
if mode=='verify':
    r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='candidate_return',receipt=rr,control=r['result']['control']))
    stem='carrand_native195_return_verified_v1';module='verify_carrand_native195_return_v1'
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'))
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for n in ('return_carrand_native195_v1','verify_carrand_native195_return_v1','prepare_carrand_native195_return_v1','carrand_fit_region_native_source_v1','carrand_fit_region_native_source_v2','saral_driver_controls_v1','saral_driver_controls_v2'):
    sources[T+n+'.py']=ref(T+n+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
