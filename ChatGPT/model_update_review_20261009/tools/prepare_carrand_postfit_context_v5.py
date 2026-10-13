"""Bind comprehensive post-fit support inventory at a safe serial boundary."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('build','verify'));a=ap.parse_args()
    cfg=read(P+'carrand_expanded_spread_verified_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs'].pop('candidate',None)
    membership=read(cfg['inputs']['membership']['path'])
    support=read(membership['inputs']['fit_support']['path']);upper=read(support['inputs']['upper']['path'])
    legacy=upper['inputs']['partition'];partition=ref(legacy['path'])
    assert partition['sha256']==legacy['sha256']
    cfg['inputs']['global_partition']=partition
    cfg['inputs']['failed_inventory']=ref(E+'carrand_postfit_context_v1.json')
    cfg['inputs']['failed_class_assumption']=ref(E+'carrand_postfit_context_v2.json')
    cfg['inputs']['failed_optional_island_read']=ref(E+'carrand_postfit_context_v3.json')
    diagnosis,diagnostic_ref=passed('carrand_postfit_class_diagnostic_v1')
    cfg['inputs']['class_diagnostic']=diagnosis['result']['control']
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_postfit_context_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_postfit_context_v1.json')
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_postfit_context_v1.json').exists()
    stem='carrand_postfit_context_v5' if a.phase=='build' else 'carrand_postfit_context_verified_v5'
    module='survey_carrand_postfit_context_v5' if a.phase=='build' else 'verify_carrand_postfit_context_v5'
    if a.phase=='verify':
        r,rr=passed('carrand_postfit_context_v5');cfg['inputs']['candidate']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='postfit_context',receipt=rr,control=r['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['algorithm_signature']='carrand-postfit-context-v1|'+cfg['inputs']['followers']['sha256']
    sources={r['path']:r for r in deps['sources']}
    for name in ('survey_carrand_postfit_context_v5.py','verify_carrand_postfit_context_v5.py','prepare_carrand_postfit_context_v5.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
