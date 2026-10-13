"""Bind the completed full-size Region66 comparison runs."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy

cfg=read(P+'carrand_small_region_066_full_c050_v2.json')
for key,stem in (('checkpointed','carrand_small_region_066_full_c050_v2'),('uninterrupted','carrand_small_region_066_full_c300_v2')):
    result,receipt=passed(stem);cfg['inputs'][key]=result['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage=key,receipt=receipt,control=result['result']['control']))
cfg['execution']['phase']='checkpoint-check';cfg['worker_module']='verify_carrand_small_growth_equivalence_v1'
cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in ('verify_carrand_small_growth_equivalence_v1.py','prepare_carrand_small_growth_equivalence_v1.py'):sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_small_growth_equivalence_v1';save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg)
print(E+stem+'.json')
