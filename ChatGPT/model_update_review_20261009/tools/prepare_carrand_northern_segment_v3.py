"""Fresh step102 profile after the v6 host reboot; numerical recipe unchanged."""
import argparse
import json
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from launch_carrand_scoped_worker_v5 import bound, validate_policy


def prepare(step, parent_receipt):
    assert type(step) is int and step == 102
    receipt = read(parent_receipt)
    assert receipt['passed'] and receipt['accounting']['active_processes'] == 0 and not receipt['changed']
    parent = read(bound(receipt['result']['control']).relative_to(ROOT).as_posix())
    assert parent['passed'] and parent['full_growth_step_verified'] and parent['completed_steps'] == step-1
    for key in ('checkpoint', 'commit', 'parent_link'): bound(parent[key])
    proof_path = E+'carrand_segments_verified_v2.json'
    recovery_path = E+'carrand_northern_recovery_verified_v1.json'
    proof, recovery = read(proof_path), read(recovery_path)
    assert proof['passed'] and recovery['passed']
    cfg = read(P+'carrand_northern_growth_step_v2.json')
    cfg['target_step'] = step
    cfg['inputs'].update(original_worker=cfg['worker_source'], previous_growth=receipt['result']['control'],
                         segment_proof=proof['result']['control'])
    cfg.update(worker_module='grow_carrand_northern_segment_v1', worker_source=ref(T+'grow_carrand_northern_segment_v1.py'))
    deps = read(cfg['inputs']['provenance_dependencies']['path'])
    sources = {r['path']: r for r in deps['sources']}
    for name in ('grow_carrand_northern_segment_v1.py', 'carrand_segmented_growth_v2.py',
                 'launch_carrand_scoped_worker_v4.py', 'launch_carrand_scoped_worker_v5.py',
                 'prepare_carrand_northern_segment_v3.py'):
        sources[T+name] = ref(T+name)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    cfg['execution']['policy'] = ref(P+'carrand_northern_execution_policy_v4.json')
    cfg['execution']['prerequisites'] += [
        dict(stage='growth', receipt=ref(parent_receipt), control=receipt['result']['control']),
        dict(stage='full_recovery', receipt=ref(recovery_path), control=recovery['result']['control']),
        dict(stage='segmentation', receipt=ref(proof_path), control=proof['result']['control'])]
    validate_policy(cfg)
    name = 'carrand_northern_segment_%03d_v3' % step
    save(P+name+'_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P+name+'_dependencies.json')
    save(P+name+'.json', cfg)
    return E+name+'.json'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--step', type=int, required=True)
    ap.add_argument('--parent-receipt', required=True); args = ap.parse_args()
    print(prepare(args.step, args.parent_receipt))
