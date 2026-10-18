"""Bind fresh-process proof of the owned pre-fit start/ceiling assembly."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_owned_prefit_zs_ceil_v1.json')
    receipt, receipt_ref = passed('carrand_owned_prefit_zs_ceil_v1')
    candidate_ref = receipt['result']['control']
    candidate = read(candidate_ref['path'])
    assert candidate['passed'] and candidate['owned_cells'] == 7098556
    module = 'verify_carrand_owned_prefit_zs_ceil_v1'
    stem = 'carrand_owned_prefit_zs_ceil_verified_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_owned_prefit_zs_ceil_verification_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(base['inputs'],
        candidate=candidate_ref,
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage='owner_prefit_assembly', receipt=receipt_ref,
                     control=candidate_ref)]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-owned-prefit-zs-ceil-verified-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', owned_cells=candidate['owned_cells']))


if __name__ == '__main__':
    main()
