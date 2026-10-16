"""Bind the original native preparation to all59 certified additional contexts."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=('1','2','verify'));a=ap.parse_args()
    held('texture_preparation_v1')
    closed,rr=passed('carrand_texture_dependencies_closed_v1')
    cfg=read(P+'carrand_texture_dependencies_closed_v1.json');base=read(P+'carrand_remaining_preparation_part_1_v2.json')
    cfg['inputs']['closed_contexts']=closed['result']['control']
    for k in ('inherited_args','region_bindings','global_groups'):cfg['inputs'][k]=base['inputs'][k]
    cfg['inputs'].update(boundary_hold=ref(CHAIN+'HOLD_texture_preparation_v1.json'),boundary_ack=ref(CHAIN+'ACK_texture_preparation_v1.json'))
    cfg['execution']['prerequisites'] += [dict(stage='complete_preparation_inputs',receipt=rr,control=closed['result']['control'])]
    cfg['worker_module']='run_carrand_texture_preparation_v1';cfg['worker_source']=ref(T+'run_carrand_texture_preparation_v1.py')
    cfg['stage']=a.stage;cfg['region_worker_module']='verify_carrand_fit_region_preparation_v5' if a.stage=='verify' else 'build_carrand_fit_region_preparation_v5'
    cfg['region_worker']=ref(T+cfg['region_worker_module']+'.py')
    if a.stage in ('2','verify'):
        r,rr=passed('carrand_texture_preparation_part_1_v2')
        cfg['inputs'].update(primary_batch=r['result']['control'],primary_receipt=rr)
    if a.stage=='verify':
        r,rr=passed('carrand_texture_preparation_part_2_v2')
        cfg['inputs'].update(secondary_batch=r['result']['control'],secondary_receipt=rr)
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for r in read(base['inputs']['provenance_dependencies']['path'])['sources']:
        if r['path'] in sources:assert sources[r['path']]==r
        sources[r['path']]=r
    for name in ('carrand_texture_preparation_context_v1','prepare_carrand_texture_preparation_sources_v1',
        'carrand_fit_region_native_preparation_v5','build_carrand_fit_region_preparation_v5','verify_carrand_fit_region_preparation_v5',
        'carrand_controller_identity_v2','carrand_process_identity_v2','prepare_carrand_texture_preparation_v1','prepare_carrand_texture_preparation_v2','repair_carrand_texture_preparation_profile_v1','run_carrand_texture_preparation_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    key='verified' if a.stage=='verify' else 'part_'+a.stage;stem='carrand_texture_preparation_'+key+'_v2'
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(profile=P+stem+'.json',stage=a.stage,regions=59))
if __name__=='__main__':main()
