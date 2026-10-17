"""Bind completed native prefix pair to a read-only independent numerical check."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
held('native195_growth_v1');cfg=read(P+'carrand_native195_prefix025_v2.json')
cfg['execution']['phase']='checkpoint-check';cfg['execution']['prerequisites']=[]
for key,stem in (('continued','carrand_native195_segment_050_v1'),('reference','carrand_native195_reference050_v2'),('parent','carrand_native195_prefix025_v2')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
cfg.update(worker_module='verify_carrand_native195_prefix_v1',worker_source=ref(T+'verify_carrand_native195_prefix_v1.py'))
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for n in ('verify_carrand_native195_prefix_v1','prepare_carrand_native195_prefix_check_v1'):
    sources[T+n+'.py']=ref(T+n+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];stem='carrand_native195_prefix_verified_v1'
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
