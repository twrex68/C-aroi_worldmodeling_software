"""Prepare one serial large-region return, with explicit diagnostic admission."""
import argparse
import datetime
from pathlib import Path
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current, held, CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=('hold', 'return', 'verify'))
    ap.add_argument('--hold', default='large_native_return_qualification_v1')
    ap.add_argument('--region', type=int, choices=(4, 12, 121, 143))
    ap.add_argument('--growth-stem')
    ap.add_argument('--stem')
    ap.add_argument('--purpose', choices=('terminal_return', 'checkpoint_return_qualification'), default='checkpoint_return_qualification')
    ap.add_argument('--previous', default='carrand_texture_native_returns_v1')
    ap.add_argument('--previous-proof', default='carrand_texture_native_returns_verified_v1')
    a = ap.parse_args()
    assert a.hold.replace('_', '').isalnum()
    if a.stage == 'hold':
        identity = current()
        save(CHAIN+'HOLD_'+a.hold+'.json', dict(controller_pid=identity['pid'], creation_filetime=identity['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Qualify the full native return of the four larger regions using retained checkpoints, serially under policyv4. Finish the active erosion step before acknowledging; do not publish incomplete diagnostics as terminal terrain.'))
        print(dict(hold=a.hold, controller_pid=identity['pid']))
        return
    identity = held(a.hold)
    assert a.region and a.growth_stem and a.stem
    for token in (a.growth_stem, a.stem, a.previous, a.previous_proof):
        assert token.replace('_', '').isalnum()
    receipt, rr = passed(a.growth_stem)
    growth = read(receipt['result']['control']['path'])
    assert growth['passed'] and growth['full_growth_step_verified'] and all(growth['checks'].values())
    if a.purpose == 'terminal_return':
        assert growth['raw_growth_complete'] and growth['completed_steps'] == growth['inherited_total_steps'], 'Terminal schedule required'
    else:
        assert not growth['raw_growth_complete'] and growth['completed_steps'] < growth['inherited_total_steps']
    plan = read(E+'carrand_native_assembly_plan_v1.json')
    record = next(r for r in plan['regions'] if r['initial_region'] == a.region)
    prep_ref = record['preparation']
    prep = read(prep_ref['path'])
    assert prep['passed'] and prep['full_driver_prepared'] and prep['inherited_tile_steps'] == growth['inherited_total_steps']
    if a.region != 4:
        assert growth['initial_region'] == a.region
        if 'preparation' in growth['inputs']:
            assert growth['inputs']['preparation'] == prep_ref
        else:
            assert a.region == 12
            old_profile = read(P+a.growth_stem+'.json')
            assert any(r['stage'] == 'driver_preparation' and r['control'] == prep_ref for r in old_profile['execution']['prerequisites'])
    source_key = 'source' if a.region == 4 else 'regional_source'
    source_ref = growth['inputs'].get('regional_source', growth['inputs'].get('source'))
    assert prep['inputs'][source_key] == source_ref
    growth_profile_ref = ref(P+a.growth_stem+'.json')
    assert any(r['path'].replace('\\', '/') == growth_profile_ref['path'] and r['sha256'] == growth_profile_ref['sha256']
        for r in receipt['identities'])
    base = read(P+'carrand_texture_native_returns_v1.json')
    cfg = dict(worker_api='profile', initial_region=a.region, purpose=a.purpose,
        inputs=dict(runtime_probe=base['inputs']['runtime_probe'], prepared_membership=base['inputs']['prepared_membership'],
            growth=receipt['result']['control'], growth_receipt=rr, preparation=prep_ref,
            regional_source=source_ref, driver=growth['inputs']['driver'], growth_profile=growth_profile_ref,
            boundary_hold=ref(CHAIN+'HOLD_'+a.hold+'.json'), boundary_ack=ref(CHAIN+'ACK_'+a.hold+'.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check', policy=base['execution']['policy'],
            prerequisites=[dict(stage='verified_checkpoint', receipt=rr, control=receipt['result']['control'])]))
    if a.purpose == 'terminal_return':
        previous, previous_rr = passed(a.previous)
        proof, proof_rr = passed(a.previous_proof)
        proof_doc = read(proof['result']['control']['path'])
        assert proof_doc['raw_native_returns_verified'] and proof_doc['inputs']['candidate'] == previous['result']['control']
        cfg['inputs'].update(previous_returns=previous['result']['control'], previous_returns_verified=proof['result']['control'])
    module = 'return_carrand_large_region_v2'
    stem = a.stem
    if a.stage == 'verify':
        result, result_rr = passed(a.stem)
        cfg['inputs']['candidate'] = result['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='candidate_return', receipt=result_rr, control=result['result']['control']))
        module = 'verify_carrand_large_native_return_v2'
        stem += '_verified'
    cfg.update(worker_module=module, worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-large-native-return-v1|'+growth['journal_signature']+'|'+a.purpose)
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']:row for row in deps['sources']}
    for name in ('return_carrand_large_region_v2', 'verify_carrand_large_native_return_v2',
        'prepare_carrand_large_native_return_v2', 'inspect_carrand_driver_preparation_v3',
        'carrand_fit_region_native_source_v1', 'carrand_fit_region_native_source_v2',
        'carrand_native_return_v1', 'carrand_controller_identity_v2', 'carrand_process_identity_v2',
        'return_carrand_large_region_v1', 'verify_carrand_large_native_return_v1',
        'prepare_carrand_large_native_return_v1', 'repair_carrand_large_native_layout_v1'):
        sources[T+name+'.py'] = ref(T+name+'.py')
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json', cfg)
    print(dict(report=E+stem+'.json', region=a.region, completed_steps=growth['completed_steps'],
        inherited_total_steps=growth['inherited_total_steps'], purpose=a.purpose, boundary=identity['next_task']))


if __name__ == '__main__':
    main()
