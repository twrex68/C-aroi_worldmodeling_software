"""Bind bounded out-of-preparation Stage C reader comparison windows."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_outside_sparse_source_v4.json')
    prior_receipt, prior_receipt_ref = passed('carrand_outside_sparse_source_v4')
    prior_ref = prior_receipt['result']['control']
    assert read(prior_ref['path'])['outside_sparse_uncovered_within_northern_crop'] == 0
    current = read(E + 'carrand_remaining_numeric_sources_verified_v1.work/CARRAND_REMAINING_NUMERIC_SOURCES_VERIFIED_v1.json')
    background_ref = current['inputs']['background_profile']
    background = read(background_ref['path'])
    assert background['inputs']['source_binding']['path'] == P + 'carrand_source_prefix_reader_v2.json'
    module = 'compare_carrand_global_source_windows_v1'
    stem = 'carrand_global_source_windows_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_global_source_windows_v1',
                 'carrand_final_source_reader_v2',
                 'carrand_source_prefix_reader_v2'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        original_field=base['inputs']['original_field'],
        payload_inventory=base['inputs']['payload_inventory'],
        background_profile=background_ref,
        source_binding=background['inputs']['source_binding'],
        datum_binding=background['inputs']['datum_binding'],
        prior_census=prior_ref,
        catalogue102=base['inputs']['catalogue102'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage='outside_sparse_census', receipt=prior_receipt_ref,
                     control=prior_ref)]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-global-source-windows-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', windows=4))


if __name__ == '__main__':
    main()
