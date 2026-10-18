"""Prepare terminal large-region returns after the original serial controller exits.

The earlier preparer requires a live held controller. The final region has no
next-task boundary at which that controller can acknowledge a hold. This path
requires the controller's successful COMPLETE record and its exact process
identity to have exited before admitting any terminal return.
"""
import argparse

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity
from launch_carrand_scoped_worker_v5 import validate_policy


CHAIN = E + 'carrand_continuation_chain_v7/'
TERMINAL = {
    121: 'carrand_fit_region_121_segment_600_v1',
    143: 'carrand_fit_region_143_segment_600_v2',
    4: 'carrand_northern_segment_300_v2',
    12: 'carrand_fit_region_012_segment_300_v2',
}


def completed_controller():
    start = read(CHAIN + 'START.json')
    done = read(CHAIN + 'COMPLETE.json')
    launch = read(E + 'carrand_continuation_chain_v7_launch.json')
    plan_ref = ref(P + 'carrand_continuation_plan_v7.json')
    plan = read(plan_ref['path'])
    assert start['controller_pid'] == launch['controller_pid']
    assert start['plan'] == launch['plan'] == plan_ref
    for key in ('prior_launch', 'prior_start', 'prior_release',
                'prior_last_result', 'interrupted_start', 'incident',
                'preservation', 'terminal_121', 'terminal_143',
                'terminal_northern_step101'):
        assert start[key] == plan[key], key
    assert start['total_remaining_jobs'] == plan['remaining_jobs'] == 497
    assert done['passed'] and done['all_requested_raw_growth_complete']
    assert done['completed_jobs'] == start['total_remaining_jobs']
    assert not (ROOT / CHAIN / 'STOPPED.json').exists()
    last = read(CHAIN + 'JOB_%04d_RESULT.json' % done['completed_jobs'])
    assert last['passed'] and last['task']['region'] == 12
    assert last['task']['step'] == last['task']['total'] == 300
    identity = process_identity(launch['controller_pid'])
    assert not (identity.get('live', False)
                and identity['creation_filetime'] == launch['creation_filetime']), identity
    return (ref(CHAIN + 'START.json'), ref(CHAIN + 'COMPLETE.json'),
            ref(CHAIN + 'JOB_%04d_RESULT.json' % done['completed_jobs']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=('return', 'verify'))
    ap.add_argument('--region', type=int, required=True, choices=(4, 12, 121, 143))
    ap.add_argument('--stem', required=True)
    ap.add_argument('--previous', default='carrand_texture_native_returns_v1')
    ap.add_argument('--previous-proof', default='carrand_texture_native_returns_verified_v1')
    a = ap.parse_args()
    for token in (a.stem, a.previous, a.previous_proof):
        assert token.replace('_', '').isalnum()
    controller_start, controller_complete, final_result = completed_controller()
    preservation_receipt, preservation_receipt_ref = passed(
        'carrand_v7_terminal_preservation_v101')
    preservation_ref = ref(E + 'carrand_data_preservation_v101.json')
    preservation_control = preservation_receipt['result']['control']
    assert preservation_control['path'] == (E +
        'carrand_v7_terminal_preservation_v101.work/CARRAND_DATA_PRESERVATION_v101.json')
    assert ref(preservation_control['path']) == preservation_control
    assert preservation_ref['sha256'] == preservation_control['sha256']
    assert preservation_ref['bytes'] == preservation_control['bytes']
    preservation = read(preservation_ref['path'])
    assert preservation['schema'] == 'carrand-data-preservation-audit-v3-bounded'
    assert preservation['passed'] and not preservation['failures']
    assert preservation['previous_catalogue'] == ref(E + 'carrand_data_preservation_v100.json')
    growth_stem = TERMINAL[a.region]
    receipt, rr = passed(growth_stem)
    if a.region == 12:
        final = read(final_result['path'])
        assert final['receipt'] == rr and final['control'] == receipt['result']['control']
    growth = read(receipt['result']['control']['path'])
    assert growth['passed'] and growth['full_growth_step_verified'] and all(growth['checks'].values())
    assert growth['raw_growth_complete'] and growth['completed_steps'] == growth['inherited_total_steps']
    plan = read(E + 'carrand_native_assembly_plan_v1.json')
    record = next(r for r in plan['regions'] if r['initial_region'] == a.region)
    prep_ref = record['preparation']
    prep = read(prep_ref['path'])
    assert prep['passed'] and prep['full_driver_prepared']
    assert prep['inherited_tile_steps'] == growth['inherited_total_steps']
    if a.region != 4:
        assert growth['initial_region'] == a.region
        if 'preparation' in growth['inputs']:
            assert growth['inputs']['preparation'] == prep_ref
        else:
            assert a.region == 12
            old_profile = read(P + growth_stem + '.json')
            assert any(r['stage'] == 'driver_preparation' and r['control'] == prep_ref
                       for r in old_profile['execution']['prerequisites'])
    source_key = 'source' if a.region == 4 else 'regional_source'
    source_ref = growth['inputs'].get('regional_source', growth['inputs'].get('source'))
    assert prep['inputs'][source_key] == source_ref
    growth_profile_ref = ref(P + growth_stem + '.json')
    assert any(r['path'].replace('\\', '/') == growth_profile_ref['path']
               and r['sha256'] == growth_profile_ref['sha256'] for r in receipt['identities'])
    base = read(P + 'carrand_texture_native_returns_v1.json')
    cfg = dict(worker_api='profile', initial_region=a.region, purpose='terminal_return',
               inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                           prepared_membership=base['inputs']['prepared_membership'],
                           growth=receipt['result']['control'], growth_receipt=rr,
                           preparation=prep_ref, regional_source=source_ref,
                           driver=growth['inputs']['driver'], growth_profile=growth_profile_ref,
                           controller_start=controller_start,
                           controller_complete=controller_complete,
                           controller_final_result=final_result,
                           terminal_preservation=preservation_ref,
                           terminal_preservation_receipt=preservation_receipt_ref),
               execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                              policy=base['execution']['policy'], prerequisites=[
                                  dict(stage='verified_terminal_growth', receipt=rr,
                                       control=receipt['result']['control'])]))
    previous, _ = passed(a.previous)
    proof, _ = passed(a.previous_proof)
    proof_doc = read(proof['result']['control']['path'])
    assert proof_doc['raw_native_returns_verified']
    assert proof_doc['inputs']['candidate'] == previous['result']['control']
    cfg['inputs'].update(previous_returns=previous['result']['control'],
                         previous_returns_verified=proof['result']['control'])
    module = 'return_carrand_large_region_v2'
    stem = a.stem
    if a.stage == 'verify':
        result, result_rr = passed(a.stem)
        cfg['inputs']['candidate'] = result['result']['control']
        cfg['execution']['prerequisites'].append(dict(
            stage='candidate_return', receipt=result_rr,
            control=result['result']['control']))
        module = 'verify_carrand_large_native_return_v2'
        stem += '_verified'
    cfg.update(worker_module=module, worker_source=ref(T + module + '.py'),
               algorithm_signature='carrand-large-native-return-v1|'
                                   + growth['journal_signature'] + '|terminal_return')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in ('return_carrand_large_region_v2', 'verify_carrand_large_native_return_v2',
                 'prepare_carrand_terminal_large_return_v5', 'inspect_carrand_driver_preparation_v3',
                 'carrand_fit_region_native_source_v1', 'carrand_fit_region_native_source_v2',
                 'carrand_native_return_v1', 'carrand_controller_identity_v2',
                 'carrand_process_identity_v2', 'return_carrand_large_region_v1',
                 'verify_carrand_large_native_return_v1',
                 'prepare_carrand_large_native_return_v1',
                 'prepare_carrand_large_native_return_v2',
                 'repair_carrand_large_native_layout_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P + stem + '_dependencies.json')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', region=a.region,
               completed_steps=growth['completed_steps'],
               inherited_total_steps=growth['inherited_total_steps'],
               controller_complete=controller_complete))


if __name__ == '__main__':
    main()
