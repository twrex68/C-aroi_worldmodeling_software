"""Bind actual complete membership and the held serial boundary for fit support."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('build','verify'));args=parser.parse_args()
    cfg=read(P+'carrand_prepared_fit_membership_v2.json')
    deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg.pop('preparations');cfg['controller_pid']=21780
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_prepared_spread_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_prepared_spread_v1.json')
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    for key,stem in (('membership','carrand_prepared_fit_membership_v2'),
                     ('membership_verified','carrand_prepared_fit_membership_verified_v1')):
        receipt,rr=passed(stem);cfg['inputs'][key]=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=receipt['result']['control']))
    cfg['inputs']['driver']=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')
    stem='carrand_prepared_spread_v1' if args.phase=='build' else 'carrand_prepared_spread_verified_v1'
    module='build_carrand_prepared_spread_v1' if args.phase=='build' else 'verify_carrand_prepared_spread_v1'
    if args.phase=='verify':
        receipt,rr=passed('carrand_prepared_spread_v1');cfg['inputs']['candidate']=receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='spread_operand',receipt=rr,control=receipt['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['algorithm_signature']='carrand-prepared-spread-v1|'+cfg['inputs']['membership']['sha256']+'|'+cfg['inputs']['driver']['sha256']
    sources={r['path']:r for r in deps['sources']}
    for name in ('carrand_durable_metadata_v1.py','build_carrand_prepared_spread_v1.py','verify_carrand_prepared_spread_v1.py','prepare_carrand_prepared_spread_v1.py'):
        sources[T+name]=ref(T+name)
    sources[cfg['inputs']['driver']['path']]=cfg['inputs']['driver']
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
