"""Bind original native preparation to52 certified computation contexts."""
import argparse
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
ap=argparse.ArgumentParser();ap.add_argument('stage',choices=('1','2','verify'));a=ap.parse_args();state=held('growth_preparation_v1')
r,rr=passed('carrand_growth_preparation_inputs_v1');cfg=read(P+'carrand_growth_preparation_inputs_v1.json')
cfg['inputs']['closed_contexts']=r['result']['control'];cfg['inputs']['preparation_adapter']=ref(E+'carrand_growth_preparation_adapter_v1.json')
cfg['execution']['prerequisites'].append(dict(stage='complete_growth_preparation_inputs',receipt=rr,control=r['result']['control']))
cfg['stage']=a.stage;cfg['region_worker_module']='verify_carrand_fit_region_preparation_v6' if a.stage=='verify' else 'build_carrand_fit_region_preparation_v6';cfg['region_worker']=ref(T+cfg['region_worker_module']+'.py')
cfg['worker_module']='run_carrand_growth_preparation_v1';cfg['worker_source']=ref(T+'run_carrand_growth_preparation_v1.py')
if a.stage in ('2','verify'):
    r,rr=passed('carrand_growth_native_part_1_v1');cfg['inputs'].update(primary_batch=r['result']['control'],primary_receipt=rr)
if a.stage=='verify':
    r,rr=passed('carrand_growth_native_part_2_v1');cfg['inputs'].update(secondary_batch=r['result']['control'],secondary_receipt=rr)
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in ('carrand_growth_preparation_context_v1','carrand_fit_region_native_preparation_v6','build_carrand_fit_region_preparation_v6','verify_carrand_fit_region_preparation_v6','run_carrand_growth_preparation_v1','stage_carrand_growth_preparation_v1','prepare_carrand_growth_native_v1','carrand_preparation_noise_contract_v1','carrand_held_saddles_v1'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];key='verified' if a.stage=='verify' else 'part_'+a.stage;stem='carrand_growth_native_'+key+'_v1'
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
