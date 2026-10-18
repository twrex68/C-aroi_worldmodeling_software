"""Bind exact current-carry comparison to retained Region 121 source."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    prior, prior_receipt = passed('carrand_combined_carry_seams_v1')
    base = read(P + 'carrand_combined_carry_seams_v1.json')
    inventory = read(E + 'carrand_current_region_payload_inventory_v1.json')
    region = next(row for row in inventory['regions'] if row['region'] == 121)
    assert len(region['source_arrays']) == 1
    stem = 'carrand_saved_source_overlap_v1'
    module = 'compare_carrand_saved_source_overlap_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_saved_source_overlap_v1',
                 'check_carrand_combined_carry_seams_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    inputs = dict(base['inputs'])
    inputs.update(saved_source=region['source_arrays'][0]['reference'],
                  payload_inventory=ref(E + 'carrand_current_region_payload_inventory_v1.json'),
                  prior_combined=prior['result']['control'],
                  provenance_dependencies=ref(P + stem + '_dependencies.json'))
    cfg = dict(worker_api='profile', inputs=inputs,
               execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                              policy=base['execution']['policy'], prerequisites=[
                                  dict(stage='combined_carry_seams', receipt=prior_receipt,
                                       control=prior['result']['control'])]),
               worker_module=module, worker_source=ref(T + module + '.py'),
               algorithm_signature='carrand-saved-source-overlap-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', cells=4096, fields=14))


if __name__ == '__main__':
    main()
