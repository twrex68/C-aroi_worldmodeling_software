"""Bind exact current source and original v48 pass code for domain recovery."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    full, full_receipt = passed('carrand_full_native_rollout_verified_v1')
    raw, raw_receipt = passed('carrand_fit_raw_support_v1')
    prior, prior_receipt = passed('carrand_initial_domain_support_check_v1')
    tiles, tiles_receipt = passed('carrand_initial_driver_tile_map_v1')
    stem = 'carrand_final_growth_domain_v1'
    module = 'build_carrand_final_growth_domain_v1'
    base = read(P + 'carrand_full_native_rollout_verified_v1.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for path in (T + module + '.py', T + 'prepare_carrand_final_growth_domain_v1.py',
                 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py',
                 'v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py'):
        sources[path] = ref(path)
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile',
        inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                    full_native_control=full['result']['control'],
                    raw_control=raw['result']['control'],
                    initial_domain_control=prior['result']['control'],
                    initial_tile_map=tiles['result']['control'],
                    held_pass_control=ref(E + 'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json'),
                    driver_args=ref('v3_new_world/modeling/scripts/s12_medium_stage_args_v1.json'),
                    driver_source=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'),
                    sheet_geometry_source=ref('v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py'),
                    provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='full_native_source', receipt=full_receipt,
                                control=full['result']['control']),
                           dict(stage='sparse_raw', receipt=raw_receipt,
                                control=raw['result']['control']),
                           dict(stage='initial_domain_check', receipt=prior_receipt,
                                control=prior['result']['control']),
                           dict(stage='initial_tile_map', receipt=tiles_receipt,
                                control=tiles['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-final-growth-domain-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json'))


if __name__ == '__main__':
    main()
