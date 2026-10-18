"""Bind a type-3 owner's numerical input fingerprint to verified evidence."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_type3_owner25_numeric_inputs_v1'
    module='certify_carrand_type3_owner_numeric_inputs_v1'
    prep,prep_receipt=passed('carrand_type3_owner25_growth_v1')
    tile,tile_receipt=passed('carrand_type3_owner25_context_v1')
    pilot,pilot_receipt=passed('carrand_type3_owner25_pilot_v1')
    verified,verified_receipt=passed('carrand_type3_owner25_pilot_verified_v2')
    base=read(P+'carrand_type3_owner25_pilot_verified_v2.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_type3_owner25_numeric_inputs_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',selection=dict(tile_id=25,group_ids=[199]),inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        pre_growth=prep['result']['control'],
        tile_context=tile['result']['control'],
        pilot=pilot['result']['control'],
        pilot_verified=verified['result']['control'],
        driver=read(P+'carrand_type3_owner25_pilot_v1.json')['inputs']['driver'],
        inherited_args=read(P+'carrand_type3_owner25_pilot_v1.json')['inputs']['inherited_args'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='certified_pre_growth',receipt=prep_receipt,control=prep['result']['control']),
                           dict(stage='verified_current_source',receipt=tile_receipt,control=tile['result']['control']),
                           dict(stage='completed_original_driver',receipt=pilot_receipt,control=pilot['result']['control']),
                           dict(stage='independent_journal_verification',receipt=verified_receipt,control=verified['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-generic-type3-owner-numeric-input-content-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
