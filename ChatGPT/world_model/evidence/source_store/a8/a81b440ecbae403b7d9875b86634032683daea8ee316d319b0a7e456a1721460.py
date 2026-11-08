"""Bind owner-authoritative pre-fit starts and ceilings to bounded execution."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_fit_raw_support_v1.json')
    overlaps_receipt, overlaps_receipt_ref = passed('carrand_preparation_overlaps_all_v4')
    overlaps_ref = overlaps_receipt['result']['control']
    overlaps = read(overlaps_ref['path'])
    assert overlaps['passed'] and overlaps['compared_pairs'] == 247
    assert overlaps['mismatch_owner_classes']['zs']['unowned'] == 0
    assert overlaps['mismatch_owner_classes']['ceil']['unowned'] == 0
    owned_receipt, owned_receipt_ref = passed('carrand_complete_owned_native_v1_verified')
    owned_proof = owned_receipt['result']['control']
    assert read(owned_proof['path'])['raw_owned_assembly_verified']
    module = 'assemble_carrand_owned_prefit_zs_ceil_v1'
    stem = 'carrand_owned_prefit_zs_ceil_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_owned_prefit_zs_ceil_v1',
                 'check_carrand_preparation_overlaps_v4'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        payload_inventory=ref(E + 'carrand_current_region_payload_inventory_v1.json'),
        postfit_context=base['inputs']['postfit_context'],
        postfit_verified=base['inputs']['postfit_verified'],
        owned_raw=base['inputs']['owned_raw'],
        owned_raw_verified=owned_proof,
        overlaps_v4=overlaps_ref,
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage='owned_raw_verified', receipt=owned_receipt_ref,
                     control=owned_proof),
                dict(stage='overlaps_v4', receipt=overlaps_receipt_ref,
                     control=overlaps_ref)]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-owned-prefit-zs-ceil-v1|126-regions')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', owned_cells=7098556))


if __name__ == '__main__':
    main()
