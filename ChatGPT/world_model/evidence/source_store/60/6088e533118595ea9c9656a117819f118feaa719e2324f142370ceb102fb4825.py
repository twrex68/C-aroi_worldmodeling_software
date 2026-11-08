"""Scope the original v48 numerical tile pilot under accepted limits."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_type3_owner25_pilot_v1'
    module='grow_carrand_type3_owner_v1'
    prepared,prep_receipt=passed('carrand_type3_owner25_growth_v1')
    tile,tile_receipt=passed('carrand_type3_owner25_context_v1')
    preflight,preflight_receipt=passed('carrand_final_driver_tile_preflight_v1')
    base=read(P+'carrand_type3_owner25_growth_v1.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_type3_owner25_pilot_v1',
                 'saral_driver_controls_v1','saral_driver_controls_v2',
                 'saral_driver_growth_state_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    for name in ('cearoi_erosion_v7','cearoi_s12_sheet_geom_v2'):
        path='v3_new_world/modeling/scripts/'+name+'.py'
        sources[path]=ref(path)
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',selection=dict(tile_id=25,group_ids=[199]),inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
          pre_growth=prepared['result']['control'],
          tile_context=tile['result']['control'],
          resource_preflight=preflight['result']['control'],
          driver=base['inputs']['driver'],
          inherited_args=base['inputs']['inherited_args'],
          provenance_dependencies=ref(P+stem+'_dependencies.json')),
          execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
            policy=base['execution']['policy'],prerequisites=[
                dict(stage='certified_pre_growth',receipt=prep_receipt,
                     control=prepared['result']['control']),
                dict(stage='verified_current_source',receipt=tile_receipt,
                     control=tile['result']['control']),
                dict(stage='source_geometry_preflight',receipt=preflight_receipt,
                     control=preflight['result']['control'])]),
          worker_module=module,worker_source=ref(T+module+'.py'),
          algorithm_signature='carrand-original-v48-generic-type3-owner-numerical-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
