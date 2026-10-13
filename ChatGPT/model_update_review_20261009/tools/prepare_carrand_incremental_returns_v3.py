"""Bind completed native returns to a specified fresh acknowledged boundary."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('phase', choices=('build', 'verify'))
    ap.add_argument('--hold', required=True); ap.add_argument('--stem', required=True)
    ap.add_argument('--previous', required=True); ap.add_argument('--previous-proof', required=True)
    a = ap.parse_args()
    for v in (a.hold, a.stem, a.previous, a.previous_proof):
        assert v.replace('_', '').isalnum()
    cfg = read(P+a.previous+'.json'); deps = read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['regions'] = []
    cfg['execution']['prerequisites'] = [r for r in cfg['execution']['prerequisites'] if not r['stage'].startswith('complete_growth_')]
    cfg['inputs'].pop('candidate', None)
    cfg['inputs']['boundary_hold'] = ref(E+'carrand_continuation_chain_v2/HOLD_'+a.hold+'.json')
    cfg['inputs']['boundary_ack'] = ref(E+'carrand_continuation_chain_v2/ACK_'+a.hold+'.json')
    ack = read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/('carrand_continuation_chain_v2/RELEASE_'+a.hold+'.json')).exists()
    previous, _ = passed(a.previous); proof, _ = passed(a.previous_proof)
    cfg['inputs']['previous_returns'] = previous['result']['control']
    cfg['inputs']['previous_returns_verified'] = proof['result']['control']
    already = set(); prior = previous['result']['control']; visited = set()
    while prior:
        assert prior['sha256'] not in visited; visited.add(prior['sha256'])
        assert ref(prior['path']) == prior
        doc = read(prior['path']); already.update(r['initial_region'] for r in doc['regions'])
        prior = doc['inputs'].get('previous_returns')
    for path in sorted((ROOT/E/'carrand_continuation_chain_v2').glob('JOB_*_RESULT.json')):
        result = read(path.relative_to(ROOT).as_posix())
        if result['task']['kind'] != 'small':
            continue
        region = result['initial_region']
        if region in already:
            continue
        assert result['passed'] and result['completed_steps']==300
        receipt, rr = passed(result['task']['stem']); control = read(receipt['result']['control']['path'])
        assert control['raw_growth_complete'] and control['completed_steps']==control['inherited_total_steps']==300
        cfg['regions'].append(dict(initial_region=region, receipt=rr, control=receipt['result']['control']))
        cfg['execution']['prerequisites'].append(dict(stage='complete_growth_%03d'%region, receipt=rr, control=receipt['result']['control']))
    assert cfg['regions']
    module = 'return_carrand_completed_regions_v1' if a.phase=='build' else 'verify_carrand_completed_native_returns_v3'
    stem = a.stem if a.phase=='build' else a.stem+'_verified'
    if a.phase=='verify':
        r, rr = passed(a.stem); cfg['inputs']['candidate'] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='new_native_returns_'+a.stem, receipt=rr, control=r['result']['control']))
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    sources = {r['path']: r for r in deps['sources']}
    for name in ('prepare_carrand_incremental_returns_v3.py', 'verify_carrand_completed_native_returns_v3.py', 'carrand_durable_metadata_v1.py'):
        sources[T+name] = ref(T+name)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json', deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg); save(P+stem+'.json', cfg)
    print(dict(report=E+stem+'.json', new_regions=len(cfg['regions']), prior_regions=len(already)))


if __name__ == '__main__':
    main()
