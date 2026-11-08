"""Bind conservative type-3 owner screening to the complete native inventory."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_type3_owner_screen_v2'
    module='screen_carrand_type3_owners_v2'
    mapping,mapping_receipt=passed('carrand_final_driver_tile_map_v1')
    source,source_receipt=passed('carrand_full_native_rollout_verified_v1')
    census,census_receipt=passed('carrand_owned_missing_tiles_v1')
    base=read(P+'carrand_type3_owner25_growth_v1.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_type3_owner_screen_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        full_native_control=source['result']['control'],
        final_tile_map=mapping['result']['control'],
        final_domain_control=read(P+'carrand_final_driver_tile_map_v1.json')['inputs']['final_domain_control'],
        raw_control=read(P+'carrand_final_driver_tile_map_v1.json')['inputs']['raw_control'],
        owner_census=census['result']['control'],
        global_groups=base['inputs']['global_groups'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='verified_native_source',receipt=source_receipt,control=source['result']['control']),
                           dict(stage='original_tile_map',receipt=mapping_receipt,control=mapping['result']['control']),
                           dict(stage='disjoint_owner_census',receipt=census_receipt,control=census['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-conservative-type3-owner-screen-v2')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
