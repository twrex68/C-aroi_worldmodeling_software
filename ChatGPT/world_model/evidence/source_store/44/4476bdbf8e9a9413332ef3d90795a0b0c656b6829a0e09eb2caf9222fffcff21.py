from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

cfg=read(P+'carrand_postfit_context_v4.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_postfit_context_v1.json').exists()
cfg['worker_module']='inspect_carrand_postfit_classes_v1';cfg['worker_source']=ref(T+'inspect_carrand_postfit_classes_v1.py')
cfg['inputs']['failed_island_only_assumption']=ref(E+'carrand_postfit_context_v4.json')
sources={r['path']:r for r in deps['sources']}
for name in ('inspect_carrand_postfit_classes_v1.py','prepare_carrand_postfit_class_diagnostic_v1.py'):
    sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_postfit_class_diagnostic_v1'
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
