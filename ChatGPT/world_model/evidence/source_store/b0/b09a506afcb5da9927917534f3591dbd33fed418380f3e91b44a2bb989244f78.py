"""Bind a bounded registered-datum and physical-carry seam check."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    prior, prior_receipt = passed('carrand_source_tile_seams_v3')
    base = read(P + 'carrand_source_tile_seams_v3.json')
    prep = read(P + 'carrand_fit_region_121_context_part_06_v1.json')
    stem = 'carrand_carry_tile_seams_v3'
    module = 'check_carrand_carry_tile_seams_v3'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_carry_tile_seams_v3',
                 'carrand_saral_terrain_reader_v14',
                 'carrand_native_land_priority_v2', 'carrand_registered_datum_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        datum_binding=read(base['inputs']['background_profile']['path'])['inputs']['datum_binding'],
        terrain=ref(prep['inputs']['terrain']['path']),
        native_bank_control=ref(prep['inputs']['native_bank_control']['path']),
        native_valley_control=ref(prep['inputs']['native_valley_control']['path']),
        prior_seams=prior['result']['control'],
        catalogue102=base['inputs']['catalogue102'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='source_tile_seams_v3', receipt=prior_receipt,
                                control=prior['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-carry-tile-seams-v3')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', cells=4096))


if __name__ == '__main__':
    main()
