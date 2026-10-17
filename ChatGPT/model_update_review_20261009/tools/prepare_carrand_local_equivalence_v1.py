"""Bind both actual full-size runs for numerical equivalence verification."""
import sys
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
region=int(sys.argv[1]);assert region in (165,213)
held('local_schedules_v1');total=600 if region==165 else 300
cfg=read(P+'carrand_local_region_%03d_full_v1.json'%region)
for key,stem in (('checkpointed','carrand_local_region_%03d_segment_%03d_v1'%(region,total)),('uninterrupted','carrand_local_region_%03d_full_v1'%region)):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
cfg['execution']['phase']='checkpoint-check'
cfg['worker_module']='verify_carrand_local_equivalence_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in ('verify_carrand_local_equivalence_v1','prepare_carrand_local_equivalence_v1'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_local_region_%03d_equivalence_v1'%region
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
