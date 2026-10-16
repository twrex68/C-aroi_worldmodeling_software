"""Bind the exact completed600-step pilot pair for independent comparison."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy

held('texture_working_growth_v1')
cfg=read(P+'carrand_texture_region_077_full_c050_v1.json')
for key,stem in (('checkpointed','carrand_texture_region_077_full_c050_v1'),('uninterrupted','carrand_texture_region_077_full_c600_v1')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
cfg['execution']['phase']='checkpoint-check';cfg['worker_module']='verify_carrand_texture_growth_equivalence_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in ('verify_carrand_texture_growth_equivalence_v1','prepare_carrand_texture_growth_equivalence_v1'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_texture_growth_equivalence_v1';save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
