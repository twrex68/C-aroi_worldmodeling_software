"""Repeat unchanged spatial equations after exact whole-feature extensions."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='region110_context_v1';state=held(TAG);cfg=read(P+'carrand_growth_spatial_measurements_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
for key,stem in (('candidate','carrand_growth_expanded_saddles_v3'),('expanded_verified','carrand_growth_expanded_saddles_verified_v3')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='enlarged_'+key,receipt=rr,control=r['result']['control']))
cfg['inputs'].update(support_plan=ref(E+'carrand_growth_raw_context_plan_v3.json'),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'));cfg['controller_pid']=state['controller_pid']
sources={r['path']:r for r in deps['sources']};sources[T+'prepare_carrand_growth_spatial_v3.py']=ref(T+'prepare_carrand_growth_spatial_v3.py')
stem='carrand_growth_spatial_measurements_v3';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
