"""Return only the five newly completed regions; retain earlier native arrays."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('build','verify'));a=parser.parse_args()
    cfg=read(P+'carrand_completed_native_returns_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['regions']=[]
    cfg['execution']['prerequisites']=[r for r in cfg['execution']['prerequisites'] if not r['stage'].startswith('complete_growth_')]
    for region,version in ((38,2),(42,3),(17,3),(29,3),(3,3)):
        receipt,rr=passed('carrand_small_region_%03d_full_c050_v%d'%(region,version));c=read(receipt['result']['control']['path'])
        assert c['raw_growth_complete'] and c['completed_steps']==c['inherited_total_steps']==300
        cfg['regions'].append(dict(initial_region=region,receipt=rr,control=receipt['result']['control']))
        cfg['execution']['prerequisites'].append(dict(stage='complete_growth_%03d'%region,receipt=rr,control=receipt['result']['control']))
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_core_fit_fields_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_core_fit_fields_v1.json')
    previous,previous_receipt=passed('carrand_completed_native_returns_v1')
    cfg['inputs']['previous_returns']=previous['result']['control']
    previous_proof,previous_proof_receipt=passed('carrand_completed_native_returns_verified_v1')
    cfg['inputs']['previous_returns_verified']=previous_proof['result']['control']
    ack=read(cfg['inputs']['boundary_ack']['path']);assert ack['controller_pid']==21780 and not ack['worker_active']
    module='return_carrand_completed_regions_v1' if a.phase=='build' else 'verify_carrand_completed_native_returns_v2'
    stem='carrand_incremental_native_returns_v1' if a.phase=='build' else 'carrand_incremental_native_returns_verified_v1'
    if a.phase=='verify':
        receipt,rr=passed('carrand_incremental_native_returns_v1');cfg['inputs']['candidate']=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='completed_native_returns',receipt=rr,control=receipt['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    sources={r['path']:r for r in deps['sources']}
    for name in ('carrand_durable_metadata_v1.py','return_carrand_completed_regions_v1.py','verify_carrand_completed_native_returns_v2.py','prepare_carrand_incremental_returns_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
