"""Bind exact v48 tile preparation to verified current source and policy."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_tile32_growth_v1'
    module='prepare_carrand_tile32_growth_v1'
    tile,tile_receipt=passed('carrand_tile32_context_v1')
    verified,verified_receipt=passed('carrand_tile32_context_verified_v1')
    noise,noise_receipt=passed('carrand_tile32_family_noise_v1')
    base=read(P+'carrand_tile32_context_verified_v1.json')
    prior=read(P+'carrand_fit_region_143_preparation_part_1_v2.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_tile32_growth_profile_v1','carrand_held_saddles_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    sources[T+'carrand_source_support_v2.py']=ref(T+'carrand_source_support_v2.py')
    sources['v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py']=ref('v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        tile_context=tile['result']['control'],
        tile_verified=verified['result']['control'],
        family_noise=noise['result']['control'],
        **{name:prior['noises'][name] for name in ('family12','family6','family3')},
        driver=read(P+'carrand_final_driver_tile_map_v1.json')['inputs']['driver_source'],
        inherited_args=prior['inputs']['inherited_args'],
        region_bindings=prior['inputs']['region_bindings'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='current_tile_context',receipt=tile_receipt,
                                control=tile['result']['control']),
                           dict(stage='independent_source_check',receipt=verified_receipt,
                                control=verified['result']['control']),
                           dict(stage='verified_original_noise',receipt=noise_receipt,
                                control=noise['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-tile32-original-family-pre-growth-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':
    main()
