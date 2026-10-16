"""Bind the completed source batches to one preserved inventory."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
held('growth_source_v1');cfg=read(P+'carrand_growth_source_batch_03_verified_v1.json');cfg['batches']=[]
for i in (1,2,3):
    r,rr=passed('carrand_growth_source_batch_%02d_verified_v1'%i);cfg['batches'].append(dict(receipt=rr,control=r['result']['control']))
    cfg['execution']['prerequisites'].append(dict(stage='complete_source_batch_%02d'%i,receipt=rr,control=r['result']['control']))
module='collect_carrand_growth_sources_v1';stem='carrand_growth_sources_complete_v1'
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in (module,'prepare_carrand_growth_collection_v1'):sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-complete-context-source-collection-v1')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
