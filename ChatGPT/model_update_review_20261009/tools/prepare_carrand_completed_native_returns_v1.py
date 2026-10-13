"""Build a native-return batch using only completed300-step region receipts."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy

cfg=read(P+'carrand_prepared_fit_membership_verified_v1.json')
cfg.pop('preparations',None);cfg['regions']=[]
for region in (66,7,5,16):
    stem='carrand_small_region_%03d_full_c050_v2'%region
    r,rr=passed(stem);d=read(r['result']['control']['path'])
    assert d['raw_growth_complete'] and d['completed_steps']==d['inherited_total_steps']==300
    cfg['regions'].append(dict(initial_region=region,receipt=rr,control=r['result']['control']))
    cfg['execution']['prerequisites'].append(dict(stage='complete_growth_%03d'%region,receipt=rr,control=r['result']['control']))
r,rr=passed('carrand_prepared_fit_membership_verified_v1')
cfg['inputs']['prepared_membership']=r['result']['control']
cfg['execution']['prerequisites'].append(dict(stage='independent_prepared_membership',receipt=rr,control=r['result']['control']))
cfg['inputs']['boundary_hold']=ref(E+'carrand_small_growth_chain_v1/HOLD_carrand_native_return_v1.json')
cfg['inputs']['boundary_ack']=ref(E+'carrand_small_growth_chain_v1/ACK_carrand_native_return_v1.json')
cfg['worker_module']='return_carrand_completed_regions_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in ('return_carrand_completed_regions_v1.py','prepare_carrand_completed_native_returns_v1.py'):
    sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_completed_native_returns_v1';save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
