"""Bind the complete current Stage C carry seam proof to retained sources."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    source, source_receipt = passed('carrand_source_tile_seams_v3')
    carry, carry_receipt = passed('carrand_carry_tile_seams_v4')
    base = read(P + 'carrand_source_tile_seams_v3.json')
    prep = read(P + 'carrand_fit_region_121_context_part_06_v1.json')
    bg = read(base['inputs']['background_profile']['path'])
    stem = 'carrand_combined_carry_seams_v1'
    module = 'check_carrand_combined_carry_seams_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_combined_carry_seams_v1',
                 'carrand_final_source_reader_v2', 'carrand_registered_datum_v1',
                 'carrand_source_support_v2', 'carrand_lake_identity_v1',
                 'carrand_driver_water_priority_v1', 'carrand_saral_terrain_reader_v14',
                 'carrand_native_land_priority_v2', 'inspect_carrand_source_support_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    other = {name: ref(bg['inputs'][name]['path']) for name in
             ('source_binding', 'datum_binding', 'northern_levels',
              'northern_partition', 'identities', 'scaffold')}
    source_binding = read(other['source_binding']['path'])
    other['partition'] = ref(source_binding['inputs']['partition']['path'])
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        background_profile=base['inputs']['background_profile'],
        terrain=ref(prep['inputs']['terrain']['path']),
        native_bank_control=ref(prep['inputs']['native_bank_control']['path']),
        native_valley_control=ref(prep['inputs']['native_valley_control']['path']),
        prior_source_seams=source['result']['control'],
        prior_carry_seams=carry['result']['control'],
        catalogue102=base['inputs']['catalogue102'],
        provenance_dependencies=ref(P + stem + '_dependencies.json'), **other),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='source_tile_seams_v3', receipt=source_receipt,
                                control=source['result']['control']),
                           dict(stage='carry_tile_seams_v4', receipt=carry_receipt,
                                control=carry['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-combined-carry-seams-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', cases=2, cells_per_case=4096))


if __name__ == '__main__':
    main()
