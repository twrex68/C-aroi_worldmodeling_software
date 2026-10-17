"""Bind independent actual-source and original-branch checks after context completion."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
held('region110_context_v1');cfg=read(P+'carrand_growth_expanded_saddles_verified_v3.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
for key,stem in (('candidate','carrand_growth_expanded_saddles_v3'),('candidate_verified','carrand_growth_expanded_saddles_verified_v3'),('previous_candidate','carrand_growth_expanded_saddles_v2'),('previous_verified','carrand_growth_expanded_saddles_verified_v2'),('upland_witness','carrand_region110_upland_context_v1'),('spatial','carrand_growth_spatial_measurements_v3'),('requirements','carrand_growth_driver_requirements_v4')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='real_context_'+key,receipt=rr,control=r['result']['control']))
sources={r['path']:r for r in deps['sources']}
for name in ('verify_carrand_region110_real_context_v1','prepare_carrand_region110_real_context_proof_v1'):sources[T+name+'.py']=ref(T+name+'.py')
stem='carrand_region110_real_context_verified_v1';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module='verify_carrand_region110_real_context_v1',worker_source=ref(T+'verify_carrand_region110_real_context_v1.py'))
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
