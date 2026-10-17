"""Recheck whole-feature coverage after applying the measured extensions."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='region110_context_v1';state=held(TAG);cfg=read(P+'carrand_growth_driver_requirements_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
r,rr=passed('carrand_growth_spatial_measurements_v3');cfg['inputs'].update(contexts_verified=r['result']['control'],boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'));cfg['controller_pid']=state['controller_pid']
cfg['execution']['prerequisites'].append(dict(stage='enlarged_spatial_measurement',receipt=rr,control=r['result']['control']))
sources={r['path']:r for r in deps['sources']};sources[T+'prepare_carrand_growth_requirements_v4.py']=ref(T+'prepare_carrand_growth_requirements_v4.py')
stem='carrand_growth_driver_requirements_v4';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
