"""Bind complete nineteen-part source coverage and retained payload checks."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
held('growth_preparation_support_v1');cfg=read(P+'carrand_growth_preparation_export_01_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['parts']=[]
for i in range(1,20):
    r,rr=passed('carrand_growth_preparation_export_%02d_v1'%i);cfg['parts'].append(dict(receipt=rr,control=r['result']['control']))
    cfg['execution']['prerequisites'].append(dict(stage='ring_export_%02d'%i,receipt=rr,control=r['result']['control']))
sources={r['path']:r for r in deps['sources']}
for name in ('collect_carrand_growth_preparation_exports_v1','prepare_carrand_growth_preparation_collection_v1'):sources[T+name+'.py']=ref(T+name+'.py')
stem='carrand_growth_preparation_exports_complete_v1';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');cfg.update(worker_module='collect_carrand_growth_preparation_exports_v1',worker_source=ref(T+'collect_carrand_growth_preparation_exports_v1.py'))
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
