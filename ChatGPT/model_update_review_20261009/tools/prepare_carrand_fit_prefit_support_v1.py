"""Bind verified owner/unowned start-ceiling support to bounded merge."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_fit_raw_support_v1.json')
    stages = {}
    for name in ('carrand_owned_prefit_zs_ceil_v1',
                 'carrand_owned_prefit_zs_ceil_verified_v1',
                 'carrand_unowned_prefit_zs_ceil_v1',
                 'carrand_unowned_prefit_zs_ceil_verified_v1',
                 'carrand_fit_raw_support_v1',
                 'carrand_fit_raw_support_v1_verified'):
        receipt, receipt_ref = passed(name)
        control_ref = receipt['result']['control']
        assert read(control_ref['path'])['passed']
        stages[name] = dict(receipt=receipt_ref, control=control_ref)
    module = 'assemble_carrand_fit_prefit_support_v1'
    stem = 'carrand_fit_prefit_support_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_fit_prefit_support_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    keys = dict(owned_prefit='carrand_owned_prefit_zs_ceil_v1',
                owned_prefit_verified='carrand_owned_prefit_zs_ceil_verified_v1',
                unowned_prefit='carrand_unowned_prefit_zs_ceil_v1',
                unowned_prefit_verified='carrand_unowned_prefit_zs_ceil_verified_v1',
                raw_support='carrand_fit_raw_support_v1',
                raw_support_verified='carrand_fit_raw_support_v1_verified')
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        **{key: stages[name]['control'] for key, name in keys.items()},
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage=name, receipt=stages[name]['receipt'],
                     control=stages[name]['control'])
                for name in keys.values() if name.endswith('_verified_v1')]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-fit-prefit-support-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', sparse_cells=12379258))


if __name__ == '__main__':
    main()
