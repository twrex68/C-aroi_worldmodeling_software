"""Return all newly completed small regions at this immutable held boundary."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('build','verify'));a=ap.parse_args()
    cfg=read(P+'carrand_incremental_native_returns_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['regions']=[];cfg['execution']['prerequisites']=[r for r in cfg['execution']['prerequisites'] if not r['stage'].startswith('complete_growth_')]
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_texture_source_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_texture_source_v1.json')
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_texture_source_v1.json').exists()
    previous,_=passed('carrand_incremental_native_returns_v1');proof,_=passed('carrand_incremental_native_returns_verified_v1')
    cfg['inputs']['previous_returns']=previous['result']['control'];cfg['inputs']['previous_returns_verified']=proof['result']['control']
    already=set();prior=previous['result']['control'];visited=set()
    while prior:
        assert prior['sha256'] not in visited;visited.add(prior['sha256'])
        doc=read(prior['path']);already.update(r['initial_region'] for r in doc['regions']);prior=doc['inputs'].get('previous_returns')
    for path in sorted((ROOT/E/'carrand_continuation_chain_v2').glob('JOB_*_RESULT.json')):
        result=read(path.relative_to(ROOT).as_posix());region=result['initial_region']
        if result['task']['kind']!='small' or region in already:continue
        assert result['passed'] and result['completed_steps']==300
        receipt,rr=passed(result['task']['stem']);control=read(receipt['result']['control']['path'])
        assert control['raw_growth_complete'] and control['completed_steps']==control['inherited_total_steps']==300
        cfg['regions'].append(dict(initial_region=region,receipt=rr,control=receipt['result']['control']))
        cfg['execution']['prerequisites'].append(dict(stage='complete_growth_%03d'%region,receipt=rr,control=receipt['result']['control']))
    assert cfg['regions']
    module='return_carrand_completed_regions_v1' if a.phase=='build' else 'verify_carrand_completed_native_returns_v3'
    stem='carrand_incremental_native_returns_v2' if a.phase=='build' else 'carrand_incremental_native_returns_verified_v2'
    if a.phase=='verify':
        r,rr=passed('carrand_incremental_native_returns_v2');cfg['inputs']['candidate']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='new_native_returns',receipt=rr,control=r['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    sources={r['path']:r for r in deps['sources']}
    for name in ('prepare_carrand_incremental_returns_v2.py','verify_carrand_completed_native_returns_v3.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',new_regions=len(cfg['regions']),prior_regions=len(already)))


if __name__=='__main__':main()
