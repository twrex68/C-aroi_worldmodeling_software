"""Bind complete prepared group operands at an acknowledged serial boundary."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('verify',));a=parser.parse_args()
    cfg=read(P+'carrand_prepared_spread_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_core_fit_fields_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_core_fit_fields_v1.json')
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==cfg['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    receipt,rr=passed('carrand_prepared_spread_verified_v1')
    cfg['inputs']['spread_verified']=receipt['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='prepared_spread',receipt=rr,control=receipt['result']['control']))
    stem='carrand_core_fit_fields_v2' if a.phase=='build' else 'carrand_core_fit_fields_verified_v3'
    module='export_carrand_fit_fields_v2' if a.phase=='build' else 'verify_carrand_fit_fields_v3'
    if a.phase=='verify':
        receipt,rr=passed('carrand_core_fit_fields_v2');cfg['inputs']['candidate']=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='core_fit_fields',receipt=rr,control=receipt['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['inputs']['failed_export']=ref(E+'carrand_core_fit_fields_v1.json')
    cfg['inputs']['failed_verification']=ref(E+'carrand_core_fit_fields_verified_v2.json')
    cfg['algorithm_signature']='carrand-core-fit-fields-v1|'+cfg['inputs']['membership']['sha256']
    sources={r['path']:r for r in deps['sources']}
    for name in ('export_carrand_fit_fields_v2.py','verify_carrand_fit_fields_v3.py','prepare_carrand_fit_fields_v3.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
