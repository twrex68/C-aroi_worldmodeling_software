from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

cfg=read(P+'carrand_postfit_context_verified_v5.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].pop('candidate',None)
for key,stem in (('postfit_context','carrand_postfit_context_v5'),('texture_source','carrand_texture_source_verified_v2')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
    existing=[p for p in cfg['execution']['prerequisites'] if p['stage']==key]
    value=dict(stage=key,receipt=rr,control=r['result']['control'])
    if existing:assert existing==[value]
    else:cfg['execution']['prerequisites'].append(value)
dependencies=read(cfg['inputs']['growth_dependencies']['path']);cfg['inputs']['initial_domain']=dependencies['inputs']['initial_domain']
cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_texture_source_v1.json')
cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_texture_source_v1.json')
ack=read(cfg['inputs']['boundary_ack']['path']);assert ack['controller_pid']==21780 and not ack['worker_active']
assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_texture_source_v1.json').exists()
cfg['worker_module']='inspect_carrand_texture_growth_v1';cfg['worker_source']=ref(T+'inspect_carrand_texture_growth_v1.py')
sources={r['path']:r for r in deps['sources']}
for name in ('inspect_carrand_texture_growth_v1.py','prepare_carrand_texture_growth_v1.py','prepare_carrand_texture_growth_v2.py'):sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_texture_growth_dependencies_v2';save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
