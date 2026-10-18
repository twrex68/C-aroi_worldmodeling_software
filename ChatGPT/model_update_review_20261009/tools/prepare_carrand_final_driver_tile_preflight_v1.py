"""Bind verified final boxes to source-defined resampling/memory witnesses."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    tiles, tiles_receipt = passed('carrand_final_driver_tile_map_v1')
    verified, verified_receipt = passed('carrand_final_growth_domain_verified_v1')
    memory, memory_receipt = passed('carrand_resampled_memory_v1')
    stem = 'carrand_final_driver_tile_preflight_v1'
    module = 'preflight_carrand_final_driver_tiles_v1'
    base = read(P + 'carrand_final_driver_tile_map_v1.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for path in (T + module + '.py', T + 'prepare_carrand_final_driver_tile_preflight_v1.py',
                 'v3_new_world/modeling/scripts/cearoi_erosion_v4.py',
                 'v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py'):
        sources[path] = ref(path)
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile',
        inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                    final_tile_map=tiles['result']['control'],
                    final_domain_verified=verified['result']['control'],
                    memory_witness=memory['result']['control'],
                    geometry_control=ref(E + 'carrand_fit_region_121_geometry_v1.work/CARRAND_FIT_REGION_GEOMETRY_v1.json'),
                    driver_source=base['inputs']['driver_source'],
                    engine_source=ref('v3_new_world/modeling/scripts/cearoi_erosion_v4.py'),
                    sheet_geometry_source=ref('v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py'),
                    provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='final_tile_map', receipt=tiles_receipt,
                                control=tiles['result']['control']),
                           dict(stage='final_domain_verified', receipt=verified_receipt,
                                control=verified['result']['control']),
                           dict(stage='memory_witness', receipt=memory_receipt,
                                control=memory['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-final-driver-tile-preflight-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json'))


if __name__ == '__main__':
    main()
