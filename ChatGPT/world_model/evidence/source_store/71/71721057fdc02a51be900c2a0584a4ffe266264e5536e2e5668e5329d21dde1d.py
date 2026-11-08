"""Bind fresh-process verification of sparse Carrand pre-fit support."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_fit_prefit_support_v1.json')
    receipt, receipt_ref = passed('carrand_fit_prefit_support_v1')
    candidate_ref = receipt['result']['control']
    assert read(candidate_ref['path'])['support_cells'] == 12379258
    module = 'verify_carrand_fit_prefit_support_v1'
    stem = 'carrand_fit_prefit_support_verified_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_fit_prefit_support_verification_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(base['inputs'],
        candidate=candidate_ref,
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage='sparse_prefit_assembly', receipt=receipt_ref,
                     control=candidate_ref)]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-fit-prefit-support-verified-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', sparse_cells=12379258))


if __name__ == '__main__':
    main()
