"""Bind bounded full-native baseline/updated-source coverage diagnostic."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_fit_prefit_support_v1.json')
    field_record = read(P + 'carrand_source_carry_v3.json')['inputs']['field']
    field_ref = ref(field_record['path'])
    assert field_ref['sha256'] == field_record['sha256']
    northern_ref = ref(E + 'carrand_northern_complete_source_v1.work/CARRAND_NORTHERN_COMPLETE_SOURCE_v1.json')
    northern = read(northern_ref['path'])
    assert northern['passed'] and northern['complete_source_cells'] == 7746264
    catalogue_ref = ref(E + 'carrand_data_preservation_v102.json')
    catalogue = read(catalogue_ref['path'])
    assert catalogue['passed'] and not catalogue['failures']
    sparse_receipt, sparse_receipt_ref = passed('carrand_fit_prefit_support_verified_v1')
    sparse_proof_ref = sparse_receipt['result']['control']
    assert read(sparse_proof_ref['path'])['complete_sparse_prefit_support_verified']
    overlap_receipt, overlap_receipt_ref = passed('carrand_preparation_overlaps_all_v4')
    overlap_ref = overlap_receipt['result']['control']
    assert read(overlap_ref['path'])['compared_pairs'] == 247
    prior_receipt, prior_receipt_ref = passed('carrand_outside_sparse_source_v1')
    prior_ref = prior_receipt['result']['control']
    assert read(prior_ref['path'])['preparation']['covered'] == 6148528
    module = 'measure_carrand_outside_sparse_source_v2'
    stem = 'carrand_outside_sparse_source_v2'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_outside_sparse_source_v2'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[key] for key in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        original_field=field_ref,
        payload_inventory=ref(E + 'carrand_current_region_payload_inventory_v1.json'),
        sparse_prefit=ref(E + 'carrand_fit_prefit_support_v1.work/CARRAND_FIT_PREFIT_SUPPORT_v1.json'),
        sparse_prefit_verified=sparse_proof_ref,
        overlaps_v4=overlap_ref, northern_source=northern_ref,
        prior_census=prior_ref,
        catalogue102=catalogue_ref,
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage='sparse_prefit_verified', receipt=sparse_receipt_ref,
                     control=sparse_proof_ref),
                dict(stage='overlaps_v4', receipt=overlap_receipt_ref,
                     control=overlap_ref),
                dict(stage='prior_census', receipt=prior_receipt_ref,
                     control=prior_ref)]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-outside-sparse-source-v2')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', native_cells=62029824))


if __name__ == '__main__':
    main()
