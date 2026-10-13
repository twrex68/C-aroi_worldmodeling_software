"""Register independent checks for the completed native-return batch."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy

cfg=read(P+'carrand_completed_native_returns_v1.json')
r,rr=passed('carrand_completed_native_returns_v1');cfg['inputs']['candidate']=r['result']['control']
cfg['execution']['prerequisites'].append(dict(stage='completed_native_returns',receipt=rr,control=r['result']['control']))
cfg['worker_module']='verify_carrand_completed_native_returns_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in ('verify_carrand_completed_native_returns_v1.py','prepare_carrand_native_return_verification_v1.py'):
    sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_completed_native_returns_verified_v1';save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
