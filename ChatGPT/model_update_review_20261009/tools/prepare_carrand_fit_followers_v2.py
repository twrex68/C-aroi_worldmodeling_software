"""Bind follower preservation/proof at a live acknowledged serial boundary."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('build','verify'));a=parser.parse_args()
    cfg=read(P+'carrand_core_fit_fields_verified_v3.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs'].pop('candidate',None)
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_fit_followers_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_fit_followers_v1.json')
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==cfg['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_fit_followers_v1.json').exists()
    for key,stem in (('core_fields','carrand_core_fit_fields_v2'),('core_verified','carrand_core_fit_fields_verified_v3')):
        receipt,rr=passed(stem);cfg['inputs'][key]=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=receipt['result']['control']))
    cfg['inputs']['inherited_args']=ref('v3_new_world/modeling/scripts/s12_medium_stage_args_v1.json')
    cfg['inputs']['medium_chain']=ref('v3_new_world/modeling/scripts/c1_s12_medium_chain_v3.py')
    cfg['inputs']['failed_follower_scan']=ref(E+'carrand_fit_followers_v1.json')
    stem='carrand_fit_followers_v2' if a.phase=='build' else 'carrand_fit_followers_verified_v2'
    module='export_carrand_fit_followers_v2' if a.phase=='build' else 'verify_carrand_fit_followers_v2'
    if a.phase=='verify':
        receipt,rr=passed('carrand_fit_followers_v2');cfg['inputs']['candidate']=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='follower_inputs',receipt=rr,control=receipt['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['algorithm_signature']='carrand-fit-followers-v2|'+cfg['inputs']['membership']['sha256']+'|'+cfg['inputs']['driver']['sha256']
    sources={r['path']:r for r in deps['sources']}
    for name in ('export_carrand_fit_followers_v1.py','verify_carrand_fit_followers_v1.py','prepare_carrand_fit_followers_v1.py','export_carrand_fit_followers_v2.py','verify_carrand_fit_followers_v2.py','prepare_carrand_fit_followers_v2.py','export_carrand_fit_fields_v2.py','verify_carrand_fit_fields_v3.py'):
        sources[T+name]=ref(T+name)
    sources[cfg['inputs']['medium_chain']['path']]=cfg['inputs']['medium_chain']
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
