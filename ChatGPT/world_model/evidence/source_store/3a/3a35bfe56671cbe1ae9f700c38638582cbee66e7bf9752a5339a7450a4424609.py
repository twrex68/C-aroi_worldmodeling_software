"""Bind complete current source and final v48 ownership for the disjoint census."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_owned_missing_tiles_v1'
    module='classify_carrand_owned_missing_tiles_v1'
    full,full_receipt=passed('carrand_full_native_rollout_verified_v1')
    mapping,map_receipt=passed('carrand_final_driver_tile_map_v1')
    base=read(P+'carrand_final_driver_tile_map_v1.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_owned_missing_tiles_v1','map_carrand_initial_driver_tiles_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        full_native_control=full['result']['control'],
        final_domain_control=base['inputs']['final_domain_control'],
        final_tile_map=mapping['result']['control'],
        raw_control=base['inputs']['raw_control'],
        driver_source=base['inputs']['driver_source'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='complete_verified_native_source',receipt=full_receipt,
                                control=full['result']['control']),
                           dict(stage='exact_final_original_tile_map',receipt=map_receipt,
                                control=mapping['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-final-missing-disjoint-owner-inventory-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
