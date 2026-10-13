"""Bind original spread over the follower-expanded complete55-group core."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('build','verify'));a=parser.parse_args()
    cfg=read(P+'carrand_fit_followers_verified_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs'].pop('candidate',None)
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==cfg['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_fit_followers_v1.json').exists()
    for key,stem in (('followers','carrand_fit_followers_v2'),('followers_verified','carrand_fit_followers_verified_v2'),('previous_spread','carrand_prepared_spread_v1')):
        receipt,rr=passed(stem);cfg['inputs'][key]=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=receipt['result']['control']))
    stem='carrand_expanded_spread_v1' if a.phase=='build' else 'carrand_expanded_spread_verified_v1'
    module='build_carrand_expanded_spread_v1' if a.phase=='build' else 'verify_carrand_expanded_spread_v1'
    if a.phase=='verify':
        receipt,rr=passed('carrand_expanded_spread_v1');cfg['inputs']['candidate']=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='expanded_spread',receipt=rr,control=receipt['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['algorithm_signature']='carrand-expanded-spread-v1|'+cfg['inputs']['followers']['sha256']+'|'+cfg['inputs']['driver']['sha256']
    sources={r['path']:r for r in deps['sources']}
    for name in ('build_carrand_expanded_spread_v1.py','verify_carrand_expanded_spread_v1.py','prepare_carrand_expanded_spread_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
