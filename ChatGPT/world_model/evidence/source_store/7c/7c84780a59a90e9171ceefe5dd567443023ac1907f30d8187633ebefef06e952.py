"""Bind a serial bounded diagnostic of regions 4 and 12's saved fields."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_fit_raw_support_v1.json')
    inventory_ref = ref(E + 'carrand_current_region_payload_inventory_v1.json')
    inventory = read(inventory_ref['path'])
    assert inventory['passed'] and inventory['region_count'] == 126
    module = 'check_carrand_preparation_overlap_v1'
    stem = 'carrand_preparation_overlap_004_012_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_preparation_overlap_v1',
                 'inventory_carrand_current_region_payloads_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        payload_inventory=inventory_ref,
        postfit_verified=base['inputs']['postfit_verified'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-preparation-overlap-v1|004-012',
        pair=[4, 12])
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', pair=cfg['pair']))


if __name__ == '__main__':
    main()
