"""Only completed600-step additional regions may enter native return."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=('return','verify'));a=ap.parse_args()
    held('texture_working_growth_v1')
    complete_path=E+'carrand_texture_growth_chain_v1/COMPLETE.json';complete=read(complete_path)
    assert complete['passed'] and complete['all59_raw_growth_complete'] and len(complete['regions'])==59
    cfg=read(P+'carrand_incremental_native_returns_v3.json')
    cfg['regions']=[];cfg['execution']['phase']='policy-check';cfg['execution']['prerequisites']=[]
    for row in complete['regions']:
        r,rr=passed('carrand_texture_region_%03d_full_c050_v1'%row['initial_region'])
        assert rr==row['receipt'] and r['result']['control']==row['control']
        c=read(row['control']['path']);assert c['completed_steps']==c['inherited_total_steps']==600 and c['raw_growth_complete']
        cfg['regions'].append({k:row[k] for k in ('initial_region','receipt','control')})
        cfg['execution']['prerequisites'].append(dict(stage='complete_growth_%03d'%row['initial_region'],receipt=rr,control=row['control']))
    cfg['inputs'].update(growth_complete=ref(complete_path),
        boundary_hold=ref(CHAIN+'HOLD_texture_working_growth_v1.json'),boundary_ack=ref(CHAIN+'ACK_texture_working_growth_v1.json'))
    r,rr=passed('carrand_texture_dependencies_closed_v1');cfg['inputs']['closed_contexts']=r['result']['control']
    for key,stem in (('previous_returns','carrand_incremental_native_returns_v3'),('previous_returns_verified','carrand_incremental_native_returns_v3_verified')):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
    module='return_carrand_completed_regions_v2';stem='carrand_texture_native_returns_v1'
    if a.stage=='verify':
        r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='candidate_native_return',receipt=rr,control=r['result']['control']))
        module='verify_carrand_completed_native_returns_v4';stem='carrand_texture_native_returns_verified_v1'
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for name in ('return_carrand_completed_regions_v2','verify_carrand_completed_native_returns_v4',
        'prepare_carrand_texture_return_sources_v1','prepare_carrand_texture_returns_v1','carrand_controller_identity_v2','carrand_process_identity_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
if __name__=='__main__':main()
