"""Bind a serial bounded diagnostic of all current region-buffer overlaps."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_fit_raw_support_v1.json')
    inventory_ref = ref(E + 'carrand_current_region_payload_inventory_v1.json')
    inventory = read(inventory_ref['path'])
    assert inventory['passed'] and inventory['region_count'] == 126
    module = 'check_carrand_preparation_overlaps_v4'
    stem = 'carrand_preparation_overlaps_all_v4'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_preparation_overlaps_v4',
                 'inventory_carrand_current_region_payloads_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        payload_inventory=inventory_ref,
        comparison_v3=ref(E + 'carrand_preparation_overlaps_all_v3.work/CARRAND_PREPARATION_OVERLAPS_v3.json'),
        postfit_context=base['inputs']['postfit_context'],
        postfit_verified=base['inputs']['postfit_verified'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-preparation-overlaps-v4|owner-classification')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', regions=126))


if __name__ == '__main__':
    main()
