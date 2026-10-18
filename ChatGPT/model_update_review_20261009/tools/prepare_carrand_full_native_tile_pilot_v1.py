"""Bind a full-size native current-carry tile pilot to prior exact proofs."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    prior, receipt = passed('carrand_saved_source_overlap_v1')
    base = read(P + 'carrand_combined_carry_seams_v1.json')
    module = 'export_carrand_full_native_tile_pilot_v1'
    stem = 'carrand_full_native_tile_pilot_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_full_native_tile_pilot_v1',
                 'check_carrand_combined_carry_seams_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    inputs = dict(base['inputs'])
    inputs.update(prior_overlap=prior['result']['control'],
                  provenance_dependencies=ref(P + stem + '_dependencies.json'))
    cfg = dict(worker_api='profile', inputs=inputs,
               execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                              policy=base['execution']['policy'], prerequisites=[
                                  dict(stage='saved_source_overlap', receipt=receipt,
                                       control=prior['result']['control'])]),
               worker_module=module, worker_source=ref(T + module + '.py'),
               algorithm_signature='carrand-full-native-tile-pilot-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', tile_cells=32768))


if __name__ == '__main__':
    main()
